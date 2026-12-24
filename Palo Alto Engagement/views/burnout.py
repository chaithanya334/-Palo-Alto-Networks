"""Page 2: Burnout Risk (matches Power BI page 2)."""
import streamlit as st

from utils import charts
from utils.kpis import headline
from utils.theme import C, kpi_card, panel_title


def render_burnout(df) -> None:
    with st.container(key="panel_p2_filter"):
        travel = st.multiselect("Business travel (this page only)", sorted(df["BusinessTravel"].unique()),
                                placeholder="All", key="p2_travel")
    if travel:
        df = df[df["BusinessTravel"].isin(travel)]
    if df.empty:
        st.warning("No employees match the current filters.")
        return

    k = headline(df)
    cards = [
        ("Burnout risk %", f'{k["high_burnout_pct"]:.1f}%', "share flagged High", C["red"]),
        ("High burnout employees", f'{k["high_burnout"]:,}', "overtime + work-life balance ≤ 2", C["magenta"]),
        ("Workload stress", f'{k["stress"]:.2f}', "average score, 0-3", C["amber"]),
    ]
    for col, card in zip(st.columns(3, gap="medium"), cards):
        col.markdown(kpi_card(*card), unsafe_allow_html=True)

    st.write("")
    c1, c2, c3 = st.columns(3, gap="large")
    with c1:
        with st.container(key="panel_p2_dept"):
            panel_title("Burnout risk % by department", "Share of staff rated High")
            charts.show(charts.dept_burnout_bar(df))
    with c2:
        with st.container(key="panel_p2_attr"):
            panel_title("Attrition by burnout level", "Does the flag predict leaving?")
            charts.show(charts.attrition_by_burnout(df))
    with c3:
        with st.container(key="panel_p2_emp"):
            panel_title("Employees by burnout level", "Headcount in each risk group")
            charts.show(charts.employees_by_burnout(df))

    left, right = st.columns(2, gap="large")
    with left:
        with st.container(key="panel_p2_heat"):
            panel_title("Overtime vs work-life balance", "Employees in each combination")
            charts.show(charts.overtime_wlb_heatmap(df))
    with right:
        with st.container(key="panel_p2_stress"):
            panel_title("Attrition climbs as stress rises", "Attrition % by workload stress score")
            charts.show(charts.stress_ladder(df))
