"""Data access layer: loads the cleaned employee dataset from CSV or SQL Server."""
from pathlib import Path
from urllib.parse import quote_plus

import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = BASE_DIR / "data" / "palo_alto_engagement_final.csv"

# ---- SQL Server settings (edit these for your machine) ----
SQL_SERVER = r"localhost"            # e.g. r".\SQLEXPRESS" or r"DESKTOP-XXXX\SQLEXPRESS"
SQL_DATABASE = "PaloAltoHR"
SQL_VIEW = "dbo.vw_EmployeeEngagement"
ODBC_DRIVER = "ODBC Driver 17 for SQL Server"   # or "ODBC Driver 18 for SQL Server"

REQUIRED_COLUMNS = [
    "EmployeeID", "Age", "Attrition", "BusinessTravel", "Department", "DistanceFromHome",
    "EnvironmentSatisfaction", "JobInvolvement", "JobLevel", "JobRole", "JobSatisfaction",
    "MonthlyIncome", "OverTime", "RelationshipSatisfaction", "WorkLifeBalance",
    "YearsAtCompany", "YearsInCurrentRole", "YearsSinceLastPromotion", "AttritionLabel",
    "OverTimeFlag", "EngagementIndex", "EngagementZ", "EngagementLevel", "LowWLBFlag",
    "BurnoutRiskScore", "BurnoutRisk", "WLBIndex", "SatisfactionStability",
    "WorkloadStressScore", "WorkloadStress", "CommuteGroup", "TenureBand",
    "StagnationFlag", "RoleBand",
]


@st.cache_data(show_spinner="Loading data from CSV...")
def load_from_csv(path: str = str(CSV_PATH)) -> pd.DataFrame:
    return pd.read_csv(path)


@st.cache_data(show_spinner="Loading data from SQL Server...", ttl=600)
def load_from_sql() -> pd.DataFrame:
    from sqlalchemy import create_engine  # imported here so CSV mode needs no ODBC driver

    odbc = (
        f"DRIVER={{{ODBC_DRIVER}}};SERVER={SQL_SERVER};DATABASE={SQL_DATABASE};"
        "Trusted_Connection=yes;TrustServerCertificate=yes;"
    )
    engine = create_engine(f"mssql+pyodbc:///?odbc_connect={quote_plus(odbc)}")
    df = pd.read_sql(f"SELECT * FROM {SQL_VIEW}", engine)
    # The view returns DepartmentName / JobRoleName plus the ID keys; align with the CSV layout
    df = df.rename(columns={"DepartmentName": "Department", "JobRoleName": "JobRole"})
    return df.drop(columns=["DepartmentID", "JobRoleID"], errors="ignore")


def validate_data(df: pd.DataFrame) -> list[str]:
    """Return a list of problems (empty list = data is healthy)."""
    issues = []
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        return [f"Missing columns: {missing}"]
    if df.isnull().sum().sum() > 0:
        issues.append("Dataset contains null values")
    if not df["EmployeeID"].is_unique:
        issues.append("EmployeeID is not unique")
    for c in ["EnvironmentSatisfaction", "JobInvolvement", "JobSatisfaction",
              "RelationshipSatisfaction", "WorkLifeBalance"]:
        if not df[c].between(1, 4).all():
            issues.append(f"{c} has values outside 1-4")
    if not df["EngagementIndex"].between(0, 100).all():
        issues.append("EngagementIndex outside 0-100")
    return issues
