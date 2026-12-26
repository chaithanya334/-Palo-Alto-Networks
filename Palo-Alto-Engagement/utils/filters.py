"""Global filter bar (same four slicers as Power BI: department, role, overtime, tenure). No sidebar."""
import pandas as pd
import streamlit as st


def _reset(t_min: int, t_max: int) -> None:
    st.session_state.f_dept = []
    st.session_state.f_role = []
    st.session_state.f_ot = "All"
    st.session_state.f_tenure = (t_min, t_max)


def render_filters(df: pd.DataFrame) -> pd.DataFrame:
    t_min, t_max = int(df["YearsAtCompany"].min()), int(df["YearsAtCompany"].max())
    with st.container(key="panel_filters"):
        c1, c2, c3, c4, c5 = st.columns([1.3, 1.6, 1.1, 1.7, 0.7], vertical_alignment="bottom")
        depts = c1.multiselect("Department", sorted(df["Department"].unique()), placeholder="All", key="f_dept")
        roles = c2.multiselect("Job role", sorted(df["JobRole"].unique()), placeholder="All", key="f_role")
        overtime = c3.radio("Overtime", ["All", "Yes", "No"], horizontal=True, key="f_ot")
        tenure = c4.slider("Tenure (years at company)", t_min, t_max, (t_min, t_max), key="f_tenure")
        c5.button("RESET", key="reset", on_click=_reset, args=(t_min, t_max), width="stretch")

    out = df
    if depts:
        out = out[out["Department"].isin(depts)]
    if roles:
        out = out[out["JobRole"].isin(roles)]
    if overtime != "All":
        out = out[out["OverTime"] == overtime]
    return out[out["YearsAtCompany"].between(*tenure)]
