
CREATE DATABASE PaloAltoHR;

USE PaloAltoHR;

SELECT COUNT(*) AS TotalRows FROM dbo.stg_Employee;
SELECT TOP 3 EmployeeID, Department, JobRole, OverTime, EngagementIndex, BurnoutRisk FROM dbo.stg_Employee;

-- Nulls in key columns
SELECT COUNT(*) - COUNT(EngagementIndex) AS NullEngagement,
       COUNT(*) - COUNT(BurnoutRisk)     AS NullBurnout,
       COUNT(*) - COUNT(Department)      AS NullDept,
       COUNT(*) - COUNT(JobRole)         AS NullRole,
       COUNT(*) - COUNT(WorkLifeBalance) AS NullWLB
FROM dbo.stg_Employee;

-- Duplicate employee IDs
SELECT EmployeeID, COUNT(*) AS Cnt
FROM dbo.stg_Employee GROUP BY EmployeeID HAVING COUNT(*) > 1;

-- Ratings outside 1-4
SELECT COUNT(*) AS InvalidRatings
FROM dbo.stg_Employee
WHERE JobInvolvement NOT BETWEEN 1 AND 4 OR JobSatisfaction NOT BETWEEN 1 AND 4
   OR EnvironmentSatisfaction NOT BETWEEN 1 AND 4 OR RelationshipSatisfaction NOT BETWEEN 1 AND 4
   OR WorkLifeBalance NOT BETWEEN 1 AND 4;

-- Re-compute Python's scores in SQL and compare (independent cross-check)
SELECT COUNT(*) AS EngagementMismatch
FROM dbo.stg_Employee
WHERE ABS(EngagementIndex - ((JobInvolvement-1)+(JobSatisfaction-1)
          +(EnvironmentSatisfaction-1)+(RelationshipSatisfaction-1))/12.0*100) > 0.1;

SELECT COUNT(*) AS BurnoutMismatch
FROM dbo.stg_Employee
WHERE BurnoutRiskScore <> (CASE WHEN OverTime='Yes' THEN 1 ELSE 0 END)
                        + (CASE WHEN WorkLifeBalance <= 2 THEN 1 ELSE 0 END);


CREATE TABLE dbo.DimDepartment (
    DepartmentID   INT IDENTITY(1,1) PRIMARY KEY,
    DepartmentName VARCHAR(40) NOT NULL UNIQUE
);
CREATE TABLE dbo.DimJobRole (
    JobRoleID   INT IDENTITY(1,1) PRIMARY KEY,
    JobRoleName VARCHAR(40) NOT NULL UNIQUE
);

INSERT INTO dbo.DimDepartment (DepartmentName) SELECT DISTINCT Department FROM dbo.stg_Employee ORDER BY Department;
INSERT INTO dbo.DimJobRole    (JobRoleName)    SELECT DISTINCT JobRole    FROM dbo.stg_Employee ORDER BY JobRole;


SELECT s.EmployeeID, d.DepartmentID, r.JobRoleID, s.Age, s.Attrition, s.AttritionLabel,
       s.BusinessTravel, s.DistanceFromHome, s.CommuteGroup, s.JobLevel, s.MonthlyIncome,
       s.OverTime, s.OverTimeFlag, s.JobInvolvement, s.JobSatisfaction, s.EnvironmentSatisfaction,
       s.RelationshipSatisfaction, s.WorkLifeBalance, s.YearsAtCompany, s.TenureBand,
       s.YearsInCurrentRole, s.RoleBand, s.YearsSinceLastPromotion, s.StagnationFlag,
       s.EngagementIndex, s.EngagementZ, s.EngagementLevel, s.LowWLBFlag, s.BurnoutRiskScore,
       s.BurnoutRisk, s.WLBIndex, s.SatisfactionStability, s.WorkloadStressScore, s.WorkloadStress
INTO dbo.FactEmployee
FROM dbo.stg_Employee s
JOIN dbo.DimDepartment d ON d.DepartmentName = s.Department
JOIN dbo.DimJobRole    r ON r.JobRoleName    = s.JobRole;


ALTER TABLE dbo.FactEmployee ALTER COLUMN EmployeeID INT NOT NULL;
ALTER TABLE dbo.FactEmployee ADD CONSTRAINT PK_FactEmployee PRIMARY KEY (EmployeeID);
ALTER TABLE dbo.FactEmployee ADD CONSTRAINT FK_Fact_Dept FOREIGN KEY (DepartmentID) REFERENCES dbo.DimDepartment(DepartmentID);
ALTER TABLE dbo.FactEmployee ADD CONSTRAINT FK_Fact_Role FOREIGN KEY (JobRoleID)    REFERENCES dbo.DimJobRole(JobRoleID);


SELECT (SELECT COUNT(*) FROM dbo.DimDepartment) AS Departments,
       (SELECT COUNT(*) FROM dbo.DimJobRole)    AS JobRoles,
       (SELECT COUNT(*) FROM dbo.FactEmployee)  AS FactRows;

SELECT ROUND(AVG(EngagementIndex), 1)                                        AS AvgEngagement,
       ROUND(100.0 * SUM(CASE WHEN BurnoutRisk='High' THEN 1 ELSE 0 END) / COUNT(*), 1) AS HighBurnoutPct,
       ROUND(AVG(WorkLifeBalance * 1.0), 2)                                  AS AvgWLB,
       ROUND(AVG(SatisfactionStability), 1)                                  AS AvgStability,
       ROUND(AVG(WorkloadStressScore * 1.0), 2)                              AS AvgWorkloadStress,
       ROUND(100.0 * AVG(Attrition * 1.0), 1)                                AS AttritionPct
FROM dbo.FactEmployee;

-- Overtime vs non-overtime
SELECT OverTime, COUNT(*) AS Employees,
       ROUND(AVG(EngagementIndex),1) AS AvgEngagement,
       ROUND(100.0*AVG(Attrition*1.0),1) AS AttritionPct
FROM dbo.FactEmployee GROUP BY OverTime;

-- Workload stress ladder
SELECT WorkloadStressScore, COUNT(*) AS Employees,
       ROUND(AVG(EngagementIndex),1) AS AvgEngagement,
       ROUND(100.0*AVG(Attrition*1.0),1) AS AttritionPct
FROM dbo.FactEmployee GROUP BY WorkloadStressScore ORDER BY WorkloadStressScore;

-- Tenure x Overtime
SELECT TenureBand, OverTime, COUNT(*) AS Employees,
       ROUND(100.0*AVG(Attrition*1.0),1) AS AttritionPct
FROM dbo.FactEmployee GROUP BY TenureBand, OverTime ORDER BY TenureBand, OverTime;

SELECT d.DepartmentName,
       COUNT(*) AS Employees,
       SUM(CASE WHEN f.BurnoutRisk='High' THEN 1 ELSE 0 END) AS HighBurnout,
       ROUND(100.0*SUM(CASE WHEN f.BurnoutRisk='High' THEN 1 ELSE 0 END)/COUNT(*),1) AS HighBurnoutPct,
       ROUND(AVG(f.EngagementIndex),1) AS AvgEngagement
FROM dbo.FactEmployee f
JOIN dbo.DimDepartment d ON d.DepartmentID = f.DepartmentID
GROUP BY d.DepartmentName
ORDER BY HighBurnoutPct DESC;

-- Rank roles by attrition
SELECT r.JobRoleName, COUNT(*) AS Employees,
       ROUND(100.0*AVG(f.Attrition*1.0),1) AS AttritionPct,
       RANK() OVER (ORDER BY AVG(f.Attrition*1.0) DESC) AS AttritionRank
FROM dbo.FactEmployee f
JOIN dbo.DimJobRole r ON r.JobRoleID = f.JobRoleID
GROUP BY r.JobRoleName
ORDER BY AttritionRank;

-- Engagement quartiles and the attrition in each
WITH q AS (
    SELECT EngagementIndex, Attrition, NTILE(4) OVER (ORDER BY EngagementIndex) AS Quartile
    FROM dbo.FactEmployee
)
SELECT Quartile, COUNT(*) AS Employees, MIN(EngagementIndex) AS MinEng, MAX(EngagementIndex) AS MaxEng,
       ROUND(100.0*AVG(Attrition*1.0),1) AS AttritionPct
FROM q GROUP BY Quartile ORDER BY Quartile;

WITH Priority AS (
    SELECT f.EmployeeID, d.DepartmentName
    FROM dbo.FactEmployee f
    JOIN dbo.DimDepartment d ON d.DepartmentID = f.DepartmentID
    WHERE f.BurnoutRisk = 'High' AND f.EngagementLevel = 'Low'
)
SELECT DepartmentName, COUNT(*) AS PriorityEmployees
FROM Priority GROUP BY DepartmentName;


CREATE VIEW dbo.vw_EmployeeEngagement AS
SELECT f.*, d.DepartmentName, r.JobRoleName
FROM dbo.FactEmployee f
JOIN dbo.DimDepartment d ON d.DepartmentID = f.DepartmentID
JOIN dbo.DimJobRole    r ON r.JobRoleID    = f.JobRoleID;


CREATE VIEW dbo.vw_PriorityEmployees AS
SELECT EmployeeID, DepartmentName, JobRoleName, EngagementIndex, WorkLifeBalance, OverTime, BusinessTravel
FROM dbo.vw_EmployeeEngagement
WHERE BurnoutRisk = 'High' AND EngagementLevel = 'Low';


CREATE PROCEDURE dbo.usp_LowEngagementAlerts
    @Department  VARCHAR(40)  = NULL,    
    @OverTimeOnly BIT         = 0,
    @MaxEngagement DECIMAL(5,1) = 50.0
AS
BEGIN
    SET NOCOUNT ON;
    SELECT EmployeeID, DepartmentName, JobRoleName, EngagementIndex, BurnoutRisk, OverTime, WorkLifeBalance
    FROM dbo.vw_EmployeeEngagement
    WHERE EngagementIndex < @MaxEngagement
      AND (@Department IS NULL OR DepartmentName = @Department)
      AND (@OverTimeOnly = 0 OR OverTime = 'Yes')
    ORDER BY EngagementIndex, EmployeeID;
END;


-- test them
SELECT TOP 5 * FROM dbo.vw_PriorityEmployees ORDER BY EngagementIndex, EmployeeID;
EXEC dbo.usp_LowEngagementAlerts;