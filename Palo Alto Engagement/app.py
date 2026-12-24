import streamlit as st

from utils.data_loader import load_from_csv, load_from_sql, validate_data
from utils.filters import render_filters
from utils.theme import inject_css
from views.action import render_action
from views.burnout import render_burnout
from views.career import render_career
from views.home import render_home

st.set_page_config(page_title="Palo Alto Networks | People Analytics", page_icon="📊",
                   layout="wide", initial_sidebar_state="collapsed")
inject_css()

# ---------- top bar (no sidebar: the data-link control lives in a popover) ----------
brand_col, link_col = st.columns([5, 1])
brand_col.markdown('<div class="brand">PALO ALTO NETWORKS <b>//</b> PEOPLE ANALYTICS</div>', unsafe_allow_html=True)
with link_col:
    with st.popover("⚙ DATA LINK", width="stretch"):
        st.radio("Data source", ["CSV file", "SQL Server"], key="source")
source = st.session_state.get("source", "CSV file")
source_label = "CSV" if source == "CSV file" else "SQL SERVER"

# ---------- data connection ----------
try:
    df = load_from_csv() if source == "CSV file" else load_from_sql()
except Exception as e:
    st.error(f"Could not load data from {source}. Open ⚙ DATA LINK to switch source.")
    st.exception(e)
    st.stop()

issues = validate_data(df)
if issues:
    st.error("Data check failed: " + "; ".join(issues))
    st.stop()

# ---------- global filters (same slicers as Power BI, shared by all four pages) ----------
fdf = render_filters(df)
if fdf.empty:
    st.warning("No employees match the current filters. Press RESET or widen the selection.")
    st.stop()

# ---------- navigation: one tab per Power BI page ----------
tab1, tab2, tab3, tab4 = st.tabs(["◈ ENGAGEMENT HEALTH", "◈ BURNOUT RISK",
                                  "◈ ROLE & CAREER STAGE", "◈ MANAGER ACTION PANEL"])
with tab1:
    render_home(fdf, source_label)
with tab2:
    render_burnout(fdf)
with tab3:
    render_career(fdf)
with tab4:
    render_action(fdf)
