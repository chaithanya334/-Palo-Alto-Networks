# Employee Engagement & Burnout Diagnostic: Palo Alto Networks

An HR early-warning analysis that detects disengagement and burnout *before* they turn into attrition.
Built end to end with **Python (Google Colab), SQL Server, Power BI and Streamlit**

## The problem
Burnout often precedes attrition, but HR usually reacts late. This project builds a unified
**Engagement Index**, a **Burnout Risk** flag and supporting indicators for 1,470 employees,
then tests how they relate to attrition (16.1% of employees left).

## Key findings
| Finding | Result |
|---|---|
| Overtime is the strongest warning sign | 30.5% attrition with overtime vs 10.4% without |
| Burnout flag separates risk | 9.1% (Low) → 21.4% (Medium) → 33.3% (High) |
| Pressure stacks up | Attrition rises 4.3% → 41.9% as travel + overtime score goes 0 → 3 |
| Leavers are less engaged | 50.4 vs 58.8 average engagement |
| Engagement and burnout are separate | 56% of low-engagement staff show no burnout risk; 23 employees are both |
| Early-career risk | 51.0% attrition for first-2-year staff who work overtime |
| Stagnation did not reduce engagement | 57.9 vs 57.3 (not significant) |



## Tech stack
| Layer | Tools |
|---|---|
| Cleaning, feature engineering, EDA | Python, Pandas, NumPy, Matplotlib, Seaborn (Google Colab) |
| Database and validation | SQL Server: staging table, star schema, views, stored procedure |
| BI dashboard | Power BI: data model, DAX measures, 4 pages, synced slicers |
| Web app | Streamlit + Plotly, click-to-filter between charts |
| Statistics | SciPy, statsmodels (chi-square, Welch t-test, logistic regression) |

## Metrics
- **Engagement Index (0-100):** average of job involvement and job, environment and relationship satisfaction, rescaled from 1-4.
- **Burnout Risk:** overtime (1 point) + work-life balance ≤ 2 (1 point) → Low / Medium / High.
- **Workload Stress (0-3):** travel score + overtime.
- **Work-Life Balance Index** and **Satisfaction Stability** complete the five KPIs.

## Dashboard pages (Power BI and Streamlit)
1. **Engagement Health:** KPIs, engagement levels, department view, rating distributions
2. **Burnout Risk:** burnout by department and level, overtime × work-life balance, stress ladder
3. **Role & Career Stage:** role, level, tenure and stagnation analysis
4. **Manager Action Panel:** engagement threshold slider, alert list, priority employees

- **Live App:** [Open the Streamlit dashboard](https://avttn3hcz4r7wvhvebkhze.streamlit.app/)

## Repository structure
├── notebooks/ Colab notebook (cleaning, features, EDA)

├── sql/ SQL Server scripts (staging, star schema, views, validation)

├── powerbi/ PaloAlto_HR_Dashboard.pbix

├── streamlit_app/ app.py, utils/, views/, data/

├── docs/ research paper + screenshots

└── README.md


## Run the Streamlit app
```bash
cd streamlit_app
pip install -r requirements.txt
python -m streamlit run app.py
```
The app reads `data/palo_alto_engagement_final.csv` by default. SQL Server mode is optional (configure it in `utils/data_loader.py`).

## Verification
SQL recomputes the Engagement Index and Burnout Risk from the raw ratings with zero mismatches, and the
headline figures in Power BI and Streamlit match the Python results.

## Limitations
Observational snapshot (association, not causation); the four engagement ratings are weakly related to
each other (Cronbach's α ≈ 0); thresholds are analyst-chosen; the dataset comes from a training brief and
may be illustrative. See the research paper for details.
