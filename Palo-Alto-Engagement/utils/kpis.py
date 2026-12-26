"""KPI calculations shared by every page (same logic as the SQL views and Power BI measures)."""
import pandas as pd


def headline(df: pd.DataFrame) -> dict:
    high = df["BurnoutRisk"] == "High"
    low_eng = df["EngagementLevel"] == "Low"
    stag = df["StagnationFlag"] == 1
    return {
        "employees": len(df),
        "engagement": df["EngagementIndex"].mean(),
        "attrition": df["Attrition"].mean() * 100,
        "left": int(df["Attrition"].sum()),
        "high_burnout": int(high.sum()),
        "high_burnout_pct": high.mean() * 100,
        "wlb": df["WorkLifeBalance"].mean(),
        "stability": df["SatisfactionStability"].mean(),
        "stress": df["WorkloadStressScore"].mean(),
        "low_engagement": int(low_eng.sum()),
        "priority": int((high & low_eng).sum()),
        "stagnated": int(stag.sum()),
        "stagnation_pct": stag.mean() * 100,
        "avg_tenure": df["YearsAtCompany"].mean(),
        "avg_promo": df["YearsSinceLastPromotion"].mean(),
    }


def summary_by(df: pd.DataFrame, col: str, order=None) -> pd.DataFrame:
    """Employees, avg engagement, attrition %, high-burnout % and priority count per group."""
    d = df.assign(_hb=(df["BurnoutRisk"] == "High").astype(int),
                  _pri=((df["BurnoutRisk"] == "High") & (df["EngagementLevel"] == "Low")).astype(int))
    t = d.groupby(col).agg(Employees=("Attrition", "size"), AvgEngagement=("EngagementIndex", "mean"),
                           AttritionPct=("Attrition", "mean"), HighBurnoutPct=("_hb", "mean"),
                           Priority=("_pri", "sum"), AvgPromo=("YearsSinceLastPromotion", "mean"))
    t[["AttritionPct", "HighBurnoutPct"]] *= 100
    if order is not None:
        t = t.reindex(order)
    t["Employees"] = t["Employees"].fillna(0).astype(int)
    t["Priority"] = t["Priority"].fillna(0).astype(int)
    return t.rename_axis(col).reset_index()
