"""Page 3: Role & Career Stage (matches Power BI page 3) with click-to-filter."""
import streamlit as st

from utils import charts, interact
from utils.kpis import headline, summary_by
from utils.theme import C, kpi_card, panel_title


def _stagnation_table(df) -> str:
    d = df.assign(Status=df["StagnationFlag"].map({0: "Not stagnated", 1: "Stagnated"}))
    t = summary_by(d, "Status", ["Not stagnated", "Stagnated"])
    rows = ""
    for _, r in t.iterrows():
        if r["Employees"] == 0:
            rows += f'<tr><td>{r["Status"]}</td><td>0</td><td>–</td><td>–</td><td>–</td></tr>'
            continue
        rows += (f'<tr><td>{r["Status"]}</td><td>{r["Employees"]:,}</td><td>{r["AvgEngagement"]:.1f}</td>'
                 f'<td>{r["AttritionPct"]:.1f}%</td><td>{r["AvgPromo"]:.1f}</td></tr>')
    k = headline(df)
    rows += (f'<tr class="total"><td>Total</td><td>{k["employees"]:,}</td><td>{k["engagement"]:.1f}</td>'
             f'<td>{k["attrition"]:.1f}%</td><td>{k["avg_promo"]:.1f}</td></tr>')
    return ('<table class="holo-table"><tr><th>Career status</th><th>Employees</th><th>Engagement</th>'
            '<th>Attrition %</th><th>Avg yrs since promo</th></tr>' + rows + '</table>')


def render_career(df) -> None:
    interact.clear_bar("p3")
    dfa = interact.view(df, "p3")
    if dfa.empty:
        st.warning("The clicked selections leave no employees. Press CLEAR.")
        return
    k = headline(dfa)
    cards = [
        ("Avg tenure (yrs)", f'{k["avg_tenure"]:.1f}', "years at company", C["cyan"]),
        ("Avg yrs since promotion", f'{k["avg_promo"]:.1f}', "average", C["violet"]),
        ("Stagnated employees", f'{k["stagnated"]:,}', "3+ yrs no promotion and same role", C["amber"]),
        ("Stagnation %", f'{k["stagnation_pct"]:.1f}%', "share of selection", C["magenta"]),
    ]
    for col, card in zip(st.columns(4, gap="medium"), cards):
        col.markdown(kpi_card(*card), unsafe_allow_html=True)

    st.write("")
    left, right = st.columns(2, gap="large")
    with left:
        with st.container(key="panel_p3_role"):
            panel_title("Engagement by job role", "Weakest role on top · click a bar to filter the page")
            interact.plot("p3_role", charts.role_engagement_bar(interact.view(df, "p3", key="p3_role")))
    with right:
        with st.container(key="panel_p3_inrole"):
            panel_title("Years in role: engagement & attrition", "Bars = attrition % · line = engagement (right axis 20-70)")
            interact.plot("p3_inrole", charts.combo_chart(interact.view(df, "p3", key="p3_inrole"), "RoleBand", ["0-1", "2-3", "4-6", "7+"]))

    left, right = st.columns(2, gap="large")
    with left:
        with st.container(key="panel_p3_tenure"):
            panel_title("Tenure: engagement & attrition", "Bars = attrition % · line = engagement (right axis 20-70)")
            interact.plot("p3_tenure", charts.combo_chart(interact.view(df, "p3", key="p3_tenure"), "TenureBand", ["0-2", "3-5", "6-10", "10+"]))
    with right:
        with st.container(key="panel_p3_level"):
            panel_title("Engagement by job level", "Average engagement index · axis starts at 40")
            interact.plot("p3_level", charts.job_level_bar(interact.view(df, "p3", key="p3_level")))

    with st.container(key="panel_p3_table"):
        panel_title("Stagnated vs not stagnated: engagement and attrition",
                    "Stagnated = 3+ years since promotion and 3+ years in the same role")
        st.markdown(_stagnation_table(dfa), unsafe_allow_html=True)