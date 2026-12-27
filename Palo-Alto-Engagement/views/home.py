"""Page 1: Engagement Health (matches Power BI page 1) with click-to-filter."""
import plotly.graph_objects as go
import streamlit as st

from utils import charts, interact
from utils.kpis import headline
from utils.theme import C, kpi_card, neon_layout, panel_title

LEVELS = ["Low", "Medium", "High"]


def _gauge(value: float) -> go.Figure:
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=value,
        number=dict(font=dict(size=54, color=C["cyan"], family="Orbitron, sans-serif"), valueformat=".1f"),
        gauge=dict(
            axis=dict(range=[0, 100], tickcolor=C["muted"], tickfont=dict(color=C["muted"])),
            bar=dict(color=C["cyan"], thickness=0.28), bgcolor="rgba(0,0,0,0)", borderwidth=0,
            steps=[dict(range=[0, 50], color="rgba(255,77,109,.30)"),
                   dict(range=[50, 75], color="rgba(255,200,87,.26)"),
                   dict(range=[75, 100], color="rgba(46,242,194,.30)")],
            threshold=dict(line=dict(color=C["magenta"], width=4), thickness=0.85, value=50))))
    return neon_layout(fig, height=260, margin=dict(l=40, r=55, t=20, b=10))


def render_home(df, source: str) -> None:
    interact.clear_bar("p1")
    dfa = interact.view(df, "p1")                      # every click on this page applied
    if dfa.empty:
        st.warning("The clicked selections leave no employees. Press CLEAR.")
        return
    k = headline(dfa)

    hero, gauge = st.columns([1.35, 1], gap="large")
    with hero:
        st.markdown(
            f'<div class="hud-chip"><span class="dot"></span>System online · data check passed · {k["employees"]:,} records in view · {source}</div>'
            '<h1 class="holo-title">EMPLOYEE ENGAGEMENT<br>&amp; BURNOUT DIAGNOSTICS</h1>'
            '<p class="hero-sub">Early-warning intelligence for <b>Palo Alto Networks HR</b>. '
            'Detect disengagement and burnout <b>before</b> they turn into attrition.</p>', unsafe_allow_html=True)
    with gauge:
        with st.container(key="panel_gauge"):
            panel_title("Engagement health index", "Selection average · 0-100 · alert line at 50")
            charts.show(_gauge(k["engagement"]))

    cards = [
        ("Employees", f'{k["employees"]:,}', "records in view", C["cyan"]),
        ("Engagement index", f'{k["engagement"]:.1f}', "scale 0-100", C["violet"]),
        ("Attrition rate", f'{k["attrition"]:.1f}%', f'{k["left"]:,} employees left', C["amber"]),
        ("Work-life balance", f'{k["wlb"]:.2f}', "average rating, 1-4", C["lime"]),
        ("Satisfaction stability", f'{k["stability"]:.1f}', "consistency across ratings", C["magenta"]),
    ]
    for col, card in zip(st.columns(5, gap="medium"), cards):
        col.markdown(kpi_card(*card), unsafe_allow_html=True)

    st.write("")
    left, right = st.columns(2, gap="large")
    with left:
        with st.container(key="panel_p1_donut"):
            panel_title("Engagement level distribution", "Low < 50 · Medium 50-75 · High 75+ · click a chip to filter")
            fig = charts.engagement_donut(interact.view(df, "p1", key="p1_level"))
            chosen = interact.points("p1_level")
            fig.update_traces(pull=[0.08 if lv in chosen else 0 for lv in LEVELS])
            charts.show(fig)
            st.pills("Engagement level", LEVELS, selection_mode="multi", key=interact.wkey("p1_level"),
                     label_visibility="collapsed")
    with right:
        with st.container(key="panel_p1_dept"):
            panel_title("Engagement by department", "Average engagement index · axis starts at 40")
            interact.plot("p1_dept", charts.dept_engagement_bar(interact.view(df, "p1", key="p1_dept")))

    for row in [[("JobSatisfaction", "Job satisfaction"), ("JobInvolvement", "Job involvement")],
                [("EnvironmentSatisfaction", "Environment satisfaction"), ("RelationshipSatisfaction", "Relationship satisfaction")]]:
        for col, (field, title) in zip(st.columns(2, gap="large"), row):
            with col:
                with st.container(key=f"panel_p1_{field}"):
                    panel_title(title, "Number of employees at each rating")
                    interact.plot(f"p1_{field}", charts.rating_bar(interact.view(df, "p1", key=f"p1_{field}"), field))