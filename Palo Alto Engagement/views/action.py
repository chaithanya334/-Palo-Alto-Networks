"""Page 4: Manager Action Panel (matches Power BI page 4)."""
import streamlit as st

from utils import charts
from utils.kpis import headline
from utils.theme import C, kpi_card, panel_title


def render_action(df) -> None:
    with st.container(key="panel_p4_slider"):
        threshold = st.slider("Alert if engagement is below…", 0, 100, 50, step=5, key="threshold")

    k = headline(df)
    alerts = (df[df["EngagementIndex"] < threshold]
              .sort_values(["EngagementIndex", "EmployeeID"])
              [["EmployeeID", "Department", "JobRole", "EngagementIndex", "BurnoutRisk", "OverTime", "WorkLifeBalance"]])

    cards = [
        ("Low engagement employees", f'{k["low_engagement"]:,}', "engagement index below 50", C["amber"]),
        ("Priority employees", f'{k["priority"]:,}', "high burnout AND low engagement", C["red"]),
        ("Below threshold employees", f'{len(alerts):,}', f"engagement below {threshold}", C["cyan"]),
    ]
    for col, card in zip(st.columns(3, gap="medium"), cards):
        col.markdown(kpi_card(*card), unsafe_allow_html=True)

    st.write("")
    left, right = st.columns([2, 1], gap="large")
    with left:
        with st.container(key="panel_p4_table"):
            panel_title("Employees below the engagement threshold", f"{len(alerts):,} employees · lowest engagement first")
            st.dataframe(alerts, hide_index=True, width="stretch", height=430, column_config={
                "EmployeeID": st.column_config.NumberColumn("Employee ID", format="%d"),
                "Department": "Department", "JobRole": "Job role",
                "EngagementIndex": st.column_config.ProgressColumn("Engagement", min_value=0, max_value=100, format="%.1f"),
                "BurnoutRisk": "Burnout risk", "OverTime": "Overtime",
                "WorkLifeBalance": st.column_config.NumberColumn("Balance", format="%d")})
    with right:
        with st.container(key="panel_p4_role"):
            panel_title("Where the priority employees sit", f'{k["priority"]:,} employees · high burnout + low engagement')
            charts.show(charts.priority_by_role(df))
