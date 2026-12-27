"""All Plotly charts used by the four pages (mirrors the Power BI visuals)."""
import math

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from utils.kpis import summary_by
from utils.theme import C, neon_layout

CFG = {"displayModeBar": False}
BURNOUT_ORDER = ["Low", "Medium", "High"]
BURNOUT_COLORS = [C["lime"], C["amber"], C["red"]]


def show(fig) -> None:
    st.plotly_chart(fig, width="stretch", config=CFG)


def _pct(v, n):
    return f"{v:.1f}%" if n > 0 else "–"


# ---------------- Page 1: Engagement Health ----------------
def rating_bar(df, col) -> go.Figure:
    counts = df[col].value_counts().reindex([1, 2, 3, 4], fill_value=0)
    fig = go.Figure(go.Bar(x=["1", "2", "3", "4"], y=counts.values,
                           marker=dict(color="rgba(0,240,255,.5)", line=dict(color=C["cyan"], width=2)),
                           text=[f"{v:,}" for v in counts.values], textposition="outside",
                           textfont=dict(size=15, color="#fff"),
                           hovertemplate="Rating %{x}<br>%{y:,} employees<extra></extra>"))
    fig.update_yaxes(range=[0, max(counts.max() * 1.25, 1)], showticklabels=False)
    fig.update_xaxes(type="category", title=dict(text="1 = Low · 4 = High", font=dict(color=C["muted"], size=12)))
    return neon_layout(fig, height=250)


def engagement_donut(df) -> go.Figure:
    order = ["Low", "Medium", "High"]
    counts = df["EngagementLevel"].value_counts().reindex(order, fill_value=0)
    fig = go.Figure(go.Pie(labels=order, values=counts.values, hole=0.7, sort=False, direction="clockwise",
                           marker=dict(colors=[C["red"], C["amber"], C["lime"]], line=dict(color="#050B1A", width=3)),
                           textinfo="label+percent", textfont=dict(size=15, color="#fff"), insidetextorientation="horizontal"))
    fig.add_annotation(text=f"<b>{len(df):,}</b><br><span style='font-size:13px;color:{C['muted']}'>EMPLOYEES</span>",
                       showarrow=False, font=dict(size=26, color=C["cyan"], family="Orbitron, sans-serif"))
    return neon_layout(fig, height=310, showlegend=False, margin=dict(l=10, r=10, t=30, b=40))


def dept_engagement_bar(df) -> go.Figure:
    t = summary_by(df, "Department").sort_values("AvgEngagement")
    fig = go.Figure(go.Bar(y=t["Department"], x=t["AvgEngagement"], orientation="h",
                           marker=dict(color="rgba(42,111,219,.75)", line=dict(color="#5BA2FF", width=2)),
                           text=[f"{v:.1f}" for v in t["AvgEngagement"]], textposition="outside",
                           textfont=dict(size=15, color="#fff"), customdata=t["Employees"],
                           hovertemplate="%{y}<br>Engagement %{x:.1f}<br>%{customdata:,} employees<extra></extra>"))
    fig.update_xaxes(range=[40, max(62, t["AvgEngagement"].max() + 4)])
    return neon_layout(fig, height=300, margin=dict(l=10, r=30, t=10, b=10))


# ---------------- Page 2: Burnout Risk ----------------
def dept_burnout_bar(df) -> go.Figure:
    t = summary_by(df, "Department").sort_values("HighBurnoutPct")
    fig = go.Figure(go.Bar(y=t["Department"], x=t["HighBurnoutPct"], orientation="h",
                           marker=dict(color="rgba(138,92,255,.7)", line=dict(color=C["violet"], width=2)),
                           text=[f"{v:.1f}%" for v in t["HighBurnoutPct"]], textposition="outside",
                           textfont=dict(size=15, color="#fff"), customdata=t["Employees"],
                           hovertemplate="%{y}<br>High burnout %{x:.1f}%<br>%{customdata:,} employees<extra></extra>"))
    fig.update_xaxes(range=[0, max(t["HighBurnoutPct"].max() * 1.35, 5)], ticksuffix="%")
    return neon_layout(fig, height=290, margin=dict(l=10, r=30, t=10, b=10))


def attrition_by_burnout(df) -> go.Figure:
    t = summary_by(df, "BurnoutRisk", BURNOUT_ORDER)
    fig = go.Figure(go.Bar(x=t["BurnoutRisk"], y=t["AttritionPct"].fillna(0),
                           marker=dict(color=BURNOUT_COLORS, opacity=0.85, line=dict(color=BURNOUT_COLORS, width=2)),
                           text=[_pct(v, n) for v, n in zip(t["AttritionPct"], t["Employees"])], textposition="outside",
                           textfont=dict(size=16, color="#fff"), customdata=t["Employees"],
                           hovertemplate="%{x} risk<br>Attrition %{y:.1f}%<br>%{customdata:,} employees<extra></extra>"))
    fig.update_yaxes(range=[0, max(t["AttritionPct"].max() * 1.25 if t["AttritionPct"].notna().any() else 10, 10)], ticksuffix="%")
    return neon_layout(fig, height=290)


def employees_by_burnout(df) -> go.Figure:
    t = summary_by(df, "BurnoutRisk", BURNOUT_ORDER)
    fig = go.Figure(go.Bar(x=t["BurnoutRisk"], y=t["Employees"],
                           marker=dict(color=BURNOUT_COLORS, opacity=0.85, line=dict(color=BURNOUT_COLORS, width=2)),
                           text=[f"{v:,}" for v in t["Employees"]], textposition="outside",
                           textfont=dict(size=16, color="#fff"),
                           hovertemplate="%{x} risk<br>%{y:,} employees<extra></extra>"))
    fig.update_yaxes(range=[0, max(t["Employees"].max() * 1.2, 5)])
    return neon_layout(fig, height=290)


def overtime_wlb_heatmap(df) -> go.Figure:
    """Overtime x work-life-balance tiles (square markers so every tile is clickable)."""
    z = pd.crosstab(df["OverTime"], df["WorkLifeBalance"]).reindex(index=["No", "Yes"], columns=[1, 2, 3, 4], fill_value=0)
    xs, ys, vals = [], [], []
    for ot in ["No", "Yes"]:
        for w in [1, 2, 3, 4]:
            xs.append(str(w)); ys.append(ot); vals.append(int(z.loc[ot, w]))
    fig = go.Figure(go.Scatter(
        x=xs, y=ys, mode="markers+text", text=[f"{v:,}" for v in vals], textfont=dict(size=20, color="#fff"),
        marker=dict(symbol="square", size=80, color=vals, cmin=0, cmax=max(max(vals), 1),
                    colorscale=[[0, "#0B1D3F"], [0.5, "#5B2A9E"], [1, C["red"]]],
                    line=dict(color="rgba(0,240,255,.35)", width=1)),
        hovertemplate="Overtime %{y} · balance %{x}<br>%{text} employees<extra></extra>"))
    fig.add_shape(type="rect", x0=-0.55, x1=1.55, y0=0.55, y1=1.45, line=dict(color=C["magenta"], width=3))
    fig.add_annotation(x=0.5, y=1.72, text="HIGH BURNOUT ZONE", showarrow=False,
                       font=dict(size=12, color=C["magenta"], family="Orbitron, sans-serif"))
    fig.update_yaxes(type="category", range=[1.95, -0.6], title=dict(text="Overtime", font=dict(color=C["muted"], size=13)))
    fig.update_xaxes(type="category", range=[-0.6, 3.6],
                     title=dict(text="Work-life balance rating  (1 = Poor, 4 = Excellent)", font=dict(color=C["muted"], size=13)))
    return neon_layout(fig, height=290)


def stress_ladder(df) -> go.Figure:
    t = summary_by(df, "WorkloadStressScore", [0, 1, 2, 3]).dropna(subset=["AttritionPct"])
    x, y = t["WorkloadStressScore"], t["AttritionPct"]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=x, y=y, mode="lines", line=dict(color="rgba(255,43,214,.18)", width=16),
                             hoverinfo="skip", showlegend=False))
    fig.add_trace(go.Scatter(x=x, y=y, mode="lines+markers+text", fill="tozeroy", fillcolor="rgba(255,43,214,.12)",
                             line=dict(color=C["magenta"], width=4),
                             marker=dict(size=13, color="#050B1A", line=dict(color=C["cyan"], width=3)),
                             text=[f"{v:.1f}%" for v in y], textposition="top center", textfont=dict(size=16, color="#fff"),
                             customdata=t["Employees"], showlegend=False,
                             hovertemplate="Stress score %{x}<br>Attrition %{y:.1f}%<br>%{customdata:,} employees<extra></extra>"))
    fig.update_xaxes(range=[-0.35, 3.35], tickvals=[0, 1, 2, 3],
                     title=dict(text="Workload stress score  (travel + overtime)", font=dict(color=C["muted"], size=13)))
    fig.update_yaxes(range=[0, max(y.max() * 1.25, 10)], ticksuffix="%")
    return neon_layout(fig, height=290)


# ---------------- Page 3: Role & Career Stage ----------------
def role_engagement_bar(df) -> go.Figure:
    t = summary_by(df, "JobRole").sort_values("AvgEngagement", ascending=False)   # lowest ends up on top
    lo = min(50, math.floor(t["AvgEngagement"].min() - 3))
    fig = go.Figure(go.Bar(y=t["JobRole"], x=t["AvgEngagement"], orientation="h",
                           marker=dict(color="rgba(42,111,219,.75)", line=dict(color="#5BA2FF", width=2)),
                           text=[f"{v:.1f}" for v in t["AvgEngagement"]], textposition="outside",
                           textfont=dict(size=14, color="#fff"), customdata=t[["Employees", "AttritionPct"]],
                           hovertemplate="%{y}<br>Engagement %{x:.1f}<br>%{customdata[0]:,} employees"
                                         "<br>Attrition %{customdata[1]:.1f}%<extra></extra>"))
    fig.update_xaxes(range=[lo, max(64, t["AvgEngagement"].max() + 4)])
    return neon_layout(fig, height=360, margin=dict(l=10, r=30, t=10, b=10))


def combo_chart(df, col, order) -> go.Figure:
    t = summary_by(df, col, order)
    xs = t[col].astype(str)
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(x=xs, y=t["AttritionPct"].fillna(0), name="Attrition %",
                         marker=dict(color="rgba(255,43,214,.45)", line=dict(color=C["magenta"], width=2)),
                         text=[_pct(v, n) for v, n in zip(t["AttritionPct"], t["Employees"])], textposition="inside",
                         textfont=dict(size=14, color="#fff"), customdata=t["Employees"],
                         hovertemplate="%{x}<br>Attrition %{y:.1f}%<br>%{customdata:,} employees<extra></extra>"),
                  secondary_y=False)
    fig.add_trace(go.Scatter(x=xs, y=t["AvgEngagement"], name="Engagement Index", mode="lines+markers+text",
                             line=dict(color=C["cyan"], width=4),
                             marker=dict(size=11, color="#050B1A", line=dict(color=C["cyan"], width=3)),
                             text=[f"{v:.1f}" if pd.notna(v) else "" for v in t["AvgEngagement"]], textposition="top center",
                             textfont=dict(size=14, color=C["cyan"]),
                             hovertemplate="%{x}<br>Engagement %{y:.1f}<extra></extra>"), secondary_y=True)
    top = t["AttritionPct"].max() if t["AttritionPct"].notna().any() else 10
    fig.update_yaxes(range=[0, max(top * 1.8, 18)], ticksuffix="%", secondary_y=False)
    fig.update_yaxes(range=[20, 70], dtick=10, showgrid=False, secondary_y=True)
    return neon_layout(fig, height=330, legend=dict(orientation="h", y=1.12, x=0.5, xanchor="center",
                                                    bgcolor="rgba(0,0,0,0)", font=dict(color=C["text"], size=13)))


def job_level_bar(df) -> go.Figure:
    t = summary_by(df, "JobLevel", [1, 2, 3, 4, 5])
    fig = go.Figure(go.Bar(x=t["JobLevel"].astype(str), y=t["AvgEngagement"],
                           marker=dict(color="rgba(42,111,219,.75)", line=dict(color="#5BA2FF", width=2)),
                           text=[f"{v:.1f}" if pd.notna(v) else "–" for v in t["AvgEngagement"]], textposition="outside",
                           textfont=dict(size=15, color="#fff"), customdata=t["Employees"],
                           hovertemplate="Level %{x}<br>Engagement %{y:.1f}<br>%{customdata:,} employees<extra></extra>"))
    fig.update_yaxes(range=[40, 66])
    fig.update_xaxes(title=dict(text="Job level (1 = entry)", font=dict(color=C["muted"], size=13)))
    return neon_layout(fig, height=330)


# ---------------- Page 4: Manager Action Panel ----------------
def priority_by_role(df) -> go.Figure:
    t = summary_by(df, "JobRole")
    t = t[t["Priority"] > 0].sort_values("Priority")
    fig = go.Figure()
    if t.empty:
        fig.add_annotation(text="No priority employees in this selection", showarrow=False,
                           font=dict(size=16, color=C["muted"]))
        fig.update_xaxes(visible=False)
        fig.update_yaxes(visible=False)
    else:
        fig.add_trace(go.Bar(y=t["JobRole"], x=t["Priority"], orientation="h",
                             marker=dict(color="rgba(255,77,109,.7)", line=dict(color=C["red"], width=2)),
                             text=t["Priority"], textposition="outside", textfont=dict(size=15, color="#fff"),
                             hovertemplate="%{y}<br>%{x} priority employees<extra></extra>"))
        fig.update_xaxes(range=[0, t["Priority"].max() * 1.25], dtick=1)
    return neon_layout(fig, height=430, margin=dict(l=10, r=30, t=10, b=10))
