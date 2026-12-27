"""Page 2: Burnout Risk (matches Power BI page 2) with click-to-filter."""
import streamlit as st

from utils import charts, interact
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

    interact.clear_bar("p2")
    dfa = interact.view(df, "p2")
    if dfa.empty:
        st.warning("The clicked selections leave no employees. Press CLEAR.")
        return
    k = headline(dfa)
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
            interact.plot("p2_dept", charts.dept_burnout_bar(interact.view(df, "p2", key="p2_dept")))
    with c2:
        with st.container(key="panel_p2_attr"):
            panel_title("Attrition by burnout level", "Does the flag predict leaving?")
            interact.plot("p2_attr", charts.attrition_by_burnout(interact.view(df, "p2", key="p2_attr")))
    with c3:
        with st.container(key="panel_p2_emp"):
            panel_title("Employees by burnout level", "Headcount in each risk group")
            interact.plot("p2_emp", charts.employees_by_burnout(interact.view(df, "p2", key="p2_emp")))

    left, right = st.columns(2, gap="large")
    with left:
        with st.container(key="panel_p2_heat"):
            panel_title("Overtime vs work-life balance", "Employees in each combination · click a tile")
            interact.plot("p2_heat", charts.overtime_wlb_heatmap(interact.view(df, "p2", key="p2_heat")))
    with right:
        with st.container(key="panel_p2_stress"):
            panel_title("Attrition climbs as stress rises", "Attrition % by workload stress score")
            interact.plot("p2_stress", charts.stress_ladder(interact.view(df, "p2", key="p2_stress")))