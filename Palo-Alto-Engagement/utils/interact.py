"""Power BI-style cross-filtering.

Click a bar / point in any chart and every OTHER visual on that page re-filters, while the clicked chart
keeps all its bars and just dims the ones you did not pick (exactly how Power BI behaves).
Turn on "Sync clicks across pages" in the filter bar to carry chart clicks to all four pages.
"""
from functools import partial

import pandas as pd
import streamlit as st

from utils.charts import CFG

PAGES = ["p1", "p2", "p3", "p4"]

# chart key -> (page, {point-axis: dataframe field}).  "pills" = click chips instead of a chart.
SPECS = {
    "p1_level": ("p1", {"pills": "EngagementLevel"}),
    "p1_dept": ("p1", {"y": "Department"}),
    "p1_JobSatisfaction": ("p1", {"x": "JobSatisfaction"}),
    "p1_JobInvolvement": ("p1", {"x": "JobInvolvement"}),
    "p1_EnvironmentSatisfaction": ("p1", {"x": "EnvironmentSatisfaction"}),
    "p1_RelationshipSatisfaction": ("p1", {"x": "RelationshipSatisfaction"}),
    "p2_dept": ("p2", {"y": "Department"}),
    "p2_attr": ("p2", {"x": "BurnoutRisk"}),
    "p2_emp": ("p2", {"x": "BurnoutRisk"}),
    "p2_heat": ("p2", {"y": "OverTime", "x": "WorkLifeBalance"}),
    "p2_stress": ("p2", {"x": "WorkloadStressScore"}),
    "p3_role": ("p3", {"y": "JobRole"}),
    "p3_inrole": ("p3", {"x": "RoleBand"}),
    "p3_tenure": ("p3", {"x": "TenureBand"}),
    "p3_level": ("p3", {"x": "JobLevel"}),
    "p4_role": ("p4", {"y": "JobRole"}),
}


def _ver(page: str) -> int:
    return st.session_state.get(f"ver_{page}", 0)


def wkey(key: str) -> str:
    """Widget key; the version suffix changes on CLEAR so the old selection is forgotten."""
    return f"{key}__{_ver(SPECS[key][0])}"


def points(key: str) -> list:
    """Current selection of a chart (list of clicked points) or of the chips (list of labels)."""
    if "pills" in SPECS[key][1]:
        return list(st.session_state.get(wkey(key)) or [])
    return list(st.session_state.get("sel_store", {}).get(wkey(key), []))


def _s(v) -> str:
    """Normalise 2, 2.0 and '2' to the same text so categories compare reliably."""
    try:
        return f"{float(v):g}"
    except (TypeError, ValueError):
        return str(v)


def _ids(key: str, pts: list) -> list:
    axes = SPECS[key][1]
    return sorted(tuple(_s(p.get(ax)) for ax in axes) for p in pts)


def _store(key: str) -> None:
    """on_select callback: copy the click into our own store (Streamlit resets its state when the figure changes)."""
    state = st.session_state.get(wkey(key))
    try:
        new = list(state["selection"]["points"])
    except (KeyError, TypeError):
        new = []
    store = st.session_state.setdefault("sel_store", {})
    old = store.get(wkey(key), [])
    store[wkey(key)] = [] if (old and _ids(key, new) == _ids(key, old)) else new


def _match(col: pd.Series, value) -> pd.Series:
    return col == float(value) if pd.api.types.is_numeric_dtype(col) else col == str(value)


def _mask(df: pd.DataFrame, axes: dict, pts: list):
    if not pts:
        return None
    if "pills" in axes:
        return df[axes["pills"]].isin(pts)
    mask = pd.Series(False, index=df.index)
    for p in pts:
        m = pd.Series(True, index=df.index)
        for ax, field in axes.items():
            m &= _match(df[field], p[ax])
        mask |= m
    return mask


def view(df: pd.DataFrame, page: str, key: str | None = None) -> pd.DataFrame:
    """df filtered by every chart selection on the page (all pages when synced), except chart `key`."""
    sync = st.session_state.get("sync_pages", False)
    out = df
    for k, (pg, axes) in SPECS.items():
        if k == key or (pg != page and not sync):
            continue
        m = _mask(out, axes, points(k))
        if m is not None:
            out = out[m]
    return out


def has_selection(page: str) -> bool:
    sync = st.session_state.get("sync_pages", False)
    return any(points(k) for k, (pg, _) in SPECS.items() if sync or pg == page)


def clear(page: str | None = None) -> None:
    pages = PAGES if (page is None or st.session_state.get("sync_pages", False)) else [page]
    for pg in pages:
        st.session_state[f"ver_{pg}"] = _ver(pg) + 1


def _highlight(fig, axes: dict, pts: list) -> None:
    """Mark the clicked bars / markers as selected; Plotly dims the rest."""
    two = "x" in axes and "y" in axes
    if two:
        chosen = {(_s(p["y"]), _s(p["x"])) for p in pts}
    else:
        ax = "y" if "y" in axes else "x"
        chosen = {_s(p[ax]) for p in pts}
    for tr in fig.data:
        if tr.type == "bar":
            cats = tr.y if tr.orientation == "h" else tr.x
            keep = [_s(c) in chosen for c in cats]
        elif tr.type == "scatter" and tr.mode and "markers" in tr.mode:
            if two:
                keep = [(_s(y), _s(x)) in chosen for y, x in zip(tr.y, tr.x)]
            else:
                keep = [_s(c) in chosen for c in (tr.y if "y" in axes else tr.x)]
        else:
            continue
        tr.selectedpoints = [i for i, k in enumerate(keep) if k]
        tr.selected = dict(marker=dict(opacity=1))
        tr.unselected = dict(marker=dict(opacity=0.28))


def plot(key: str, fig) -> None:
    """Draw a clickable chart; the click is stored under SPECS[key]."""
    pts = points(key)
    if pts:
        _highlight(fig, SPECS[key][1], pts)
    st.plotly_chart(fig, key=wkey(key), on_select=partial(_store, key), selection_mode="points",
                    width="stretch", config=CFG)


def clear_bar(page: str) -> None:
    """CLEAR button, shown only when something is selected."""
    _, right = st.columns([5, 1], vertical_alignment="center")
    if has_selection(page):
        right.button("✕ CLEAR", key=f"clear_{page}", on_click=clear, args=(page,), width="stretch")
    else:
        right.markdown('<div style="height:2.6rem"></div>', unsafe_allow_html=True)   # keeps the layout from jumping