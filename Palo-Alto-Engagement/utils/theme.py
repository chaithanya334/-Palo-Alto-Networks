"""Holographic UI theme: CSS, Plotly styling helpers and small HTML components."""
import streamlit as st

C = dict(cyan="#00F0FF", magenta="#FF2BD6", violet="#8A5CFF", lime="#2EF2C2",
         amber="#FFC857", red="#FF4D6D", text="#D6ECFF", muted="#7FA6C9", grid="rgba(0,240,255,0.12)")

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;900&family=Rajdhani:wght@400;500;600;700&display=swap');
:root{--cyan:#00F0FF;--magenta:#FF2BD6;--violet:#8A5CFF;--lime:#2EF2C2;--amber:#FFC857;--red:#FF4D6D;
      --head:'Orbitron','Segoe UI',sans-serif;--body:'Rajdhani','Segoe UI',sans-serif;}

/* ---------- page background: deep space + neon glows + grid + scanlines ---------- */
html, body, [data-testid="stApp"]{
  background:
    radial-gradient(1100px 600px at 12% -8%, rgba(0,240,255,.20), transparent 60%),
    radial-gradient(900px 520px at 100% 0%, rgba(255,43,214,.16), transparent 55%),
    radial-gradient(900px 600px at 50% 115%, rgba(138,92,255,.24), transparent 60%),
    #050B1A !important;
  color:#D6ECFF; font-family:var(--body);
}
[data-testid="stApp"]::before{
  content:""; position:fixed; inset:0; pointer-events:none; z-index:0;
  background-image:linear-gradient(rgba(0,240,255,.07) 1px, transparent 1px),
                   linear-gradient(90deg, rgba(0,240,255,.07) 1px, transparent 1px);
  background-size:52px 52px;
  -webkit-mask-image:radial-gradient(ellipse at center, #000 35%, transparent 85%);
          mask-image:radial-gradient(ellipse at center, #000 35%, transparent 85%);
}
[data-testid="stApp"]::after{
  content:""; position:fixed; inset:0; pointer-events:none; z-index:50; mix-blend-mode:overlay;
  background:repeating-linear-gradient(0deg, rgba(255,255,255,.03) 0, rgba(255,255,255,.03) 1px, transparent 1px, transparent 3px);
}

/* ---------- NO sidebar, no default chrome ---------- */
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"],
[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"], footer, #MainMenu{display:none !important;}
.block-container{max-width:1400px; padding:1.2rem 2rem 3rem; position:relative; z-index:2;}

/* ---------- top bar ---------- */
.brand{font-family:var(--head); letter-spacing:.28em; font-size:.78rem; color:var(--cyan);
       text-shadow:0 0 10px rgba(0,240,255,.8); padding-top:.55rem;}
.brand b{color:var(--magenta); text-shadow:0 0 10px rgba(255,43,214,.8);}

/* ---------- hero ---------- */
.hud-chip{display:inline-flex; align-items:center; gap:.6rem; padding:.32rem .9rem; border-radius:999px;
  border:1px solid rgba(0,240,255,.45); background:rgba(0,240,255,.08); color:#9FF6FF;
  font-size:.82rem; letter-spacing:.14em; text-transform:uppercase; box-shadow:0 0 16px rgba(0,240,255,.25);}
.hud-chip .dot{width:8px; height:8px; border-radius:50%; background:var(--lime); box-shadow:0 0 10px var(--lime);
  animation:pulse 1.6s infinite;}
.holo-title{font-family:var(--head); font-weight:900; font-size:clamp(1.9rem,3.6vw,3.3rem); line-height:1.12;
  margin:1rem 0 .6rem; letter-spacing:.04em;
  background:linear-gradient(100deg,#00F0FF 0%,#8A5CFF 35%,#FF2BD6 65%,#00F0FF 100%); background-size:220% auto;
  -webkit-background-clip:text; background-clip:text; -webkit-text-fill-color:transparent; color:transparent;
  filter:drop-shadow(0 0 14px rgba(0,240,255,.45)); animation:shimmer 7s linear infinite;}
.hero-sub{font-size:1.25rem; color:#9CC4E6; max-width:640px; line-height:1.45;}
.hero-sub b{color:#E8FBFF;}

/* ---------- holographic panels (st.container(key="panel_*")) and cards ---------- */
[class*="st-key-panel"], .holo-card{
  position:relative; border-radius:14px; padding:14px 18px 10px;
  background:linear-gradient(145deg, rgba(8,30,60,.72), rgba(12,14,44,.55));
  border:1px solid rgba(0,240,255,.34);
  box-shadow:0 0 0 1px rgba(255,43,214,.07) inset, 0 0 26px rgba(0,240,255,.16), 0 14px 40px rgba(0,0,0,.5);
  -webkit-backdrop-filter:blur(10px); backdrop-filter:blur(10px);
}
[class*="st-key-panel"]::before, .holo-card::before{
  content:""; position:absolute; top:-1px; left:-1px; width:24px; height:24px; pointer-events:none;
  border-top:2px solid var(--cyan); border-left:2px solid var(--cyan); border-top-left-radius:14px;
  filter:drop-shadow(0 0 6px var(--cyan));}
[class*="st-key-panel"]::after, .holo-card::after{
  content:""; position:absolute; bottom:-1px; right:-1px; width:24px; height:24px; pointer-events:none;
  border-bottom:2px solid var(--magenta); border-right:2px solid var(--magenta); border-bottom-right-radius:14px;
  filter:drop-shadow(0 0 6px var(--magenta));}
.panel-title{font-family:var(--head); font-size:.86rem; letter-spacing:.2em; text-transform:uppercase;
  color:var(--cyan); text-shadow:0 0 10px rgba(0,240,255,.7); margin:.1rem 0 .1rem;}
.panel-sub{font-size:.95rem; color:#7FA6C9; margin-bottom:.2rem;}

/* ---------- KPI cards ---------- */
.kpi{min-height:128px; display:flex; flex-direction:column; justify-content:center; animation:glow 4s ease-in-out infinite;}
.kpi .label{font-size:.82rem; letter-spacing:.2em; text-transform:uppercase; color:#8FB6D8;}
.kpi .value{font-family:var(--head); font-weight:700; font-size:2.1rem; margin:.25rem 0 .1rem; color:var(--accent);
  text-shadow:0 0 14px var(--accent), 0 0 32px var(--accent);}
.kpi .sub{font-size:.95rem; color:#9CC4E6;}
.kpi .bar{height:3px; margin-top:.55rem; border-radius:3px; background:linear-gradient(90deg,var(--accent),transparent);
  box-shadow:0 0 10px var(--accent);}

/* ---------- insight cards ---------- */
.insight{min-height:150px;}
.insight .big{font-family:var(--head); font-weight:900; font-size:2.5rem; color:var(--accent);
  text-shadow:0 0 16px var(--accent); line-height:1.1;}
.insight .txt{margin-top:.4rem; font-size:1.08rem; color:#C9E3FA; line-height:1.35;}
.insight .tag{font-size:.74rem; letter-spacing:.22em; text-transform:uppercase; color:#7FA6C9; margin-bottom:.35rem;}

/* ---------- tabs (top navigation) - works for old (baseweb) and new (react-aria) Streamlit ---------- */
[role="tablist"]{gap:.4rem; border-bottom:1px solid rgba(0,240,255,.2);}
[role="tab"]{background:transparent; padding:.7rem 1.2rem;}
[role="tab"] p, [role="tab"] span{font-family:var(--head) !important; letter-spacing:.16em; font-size:.78rem !important;
  text-transform:uppercase; color:#A9CBEA !important; margin:0;}
[role="tab"]:hover p{color:#fff !important;}
[role="tab"][aria-selected="true"]{border-bottom:3px solid var(--cyan); box-shadow:0 10px 14px -10px var(--cyan);}
[role="tab"][aria-selected="true"] p, [role="tab"][aria-selected="true"] span{color:var(--cyan) !important; text-shadow:0 0 12px rgba(0,240,255,.9);}
[data-baseweb="tab-highlight"]{background:linear-gradient(90deg,var(--cyan),var(--magenta)) !important; height:3px !important; box-shadow:0 0 12px var(--cyan);}
[data-baseweb="tab-border"]{background:transparent !important;}

/* ---------- data-link popover button ---------- */
[data-testid="stPopover"] button{font-family:var(--head); font-size:.72rem; letter-spacing:.16em; color:var(--cyan);
  background:rgba(0,240,255,.07); border:1px solid rgba(0,240,255,.45); border-radius:999px;
  box-shadow:0 0 14px rgba(0,240,255,.25);}
[data-testid="stPopover"] button:hover{border-color:var(--magenta); color:#fff; box-shadow:0 0 18px rgba(255,43,214,.5);}

.hint{font-size:.9rem; letter-spacing:.18em; text-transform:uppercase; color:#6F95B8; text-align:center; margin-top:1.4rem;}


/* ---------- widgets, filter bar, tables ---------- */
[data-testid="stWidgetLabel"] p{font-size:.76rem !important; letter-spacing:.16em; text-transform:uppercase; color:#8FB6D8 !important;}
.st-key-panel_filters{padding:10px 18px 4px;}
.st-key-reset button{font-family:var(--head) !important; letter-spacing:.2em; font-size:.72rem; color:var(--cyan);
  background:rgba(0,240,255,.07); border:1px solid rgba(0,240,255,.45); border-radius:999px; box-shadow:0 0 14px rgba(0,240,255,.25);}
.st-key-reset button:hover{border-color:var(--magenta); color:#fff; box-shadow:0 0 18px rgba(255,43,214,.5);}
.st-key-reset button p{font-family:var(--head) !important; letter-spacing:.2em; font-size:.72rem !important;}
.holo-table{width:100%; border-collapse:collapse; font-size:1.05rem; margin:.3rem 0 .4rem;}
.holo-table th{font-family:var(--head); font-size:.72rem; letter-spacing:.16em; text-transform:uppercase; color:var(--cyan);
  text-align:right; padding:.6rem .8rem; border-bottom:1px solid rgba(0,240,255,.35);}
.holo-table td{padding:.6rem .8rem; text-align:right; border-bottom:1px dashed rgba(0,240,255,.15); color:#E8FBFF;}
.holo-table th:first-child, .holo-table td:first-child{text-align:left;}
.holo-table tr.total td{color:var(--cyan); font-weight:700; border-bottom:none;}
.holo-table .bad{color:var(--red);} .holo-table .good{color:var(--lime);}

/* ---------- cross-filter UI ---------- */
.xhint{font-size:.88rem; letter-spacing:.14em; text-transform:uppercase; color:#6F95B8; padding:.2rem 0 .1rem;}
[class*="st-key-clear_"] button{font-family:var(--head) !important; letter-spacing:.18em; font-size:.72rem; color:#fff;
  background:linear-gradient(100deg,rgba(255,43,214,.28),rgba(0,240,255,.2)); border:1px solid var(--magenta);
  border-radius:999px; box-shadow:0 0 16px rgba(255,43,214,.45);}
[class*="st-key-clear_"] button p{font-family:var(--head) !important; letter-spacing:.18em; font-size:.72rem !important; color:#fff !important;}
[data-testid="stPills"] button, [data-testid="stPills"] [role="button"]{border-radius:999px;} 

@keyframes shimmer{to{background-position:220% center}}
@keyframes pulse{0%,100%{opacity:1; transform:scale(1)}50%{opacity:.35; transform:scale(.7)}}
@keyframes glow{0%,100%{box-shadow:0 0 0 1px rgba(255,43,214,.07) inset,0 0 22px rgba(0,240,255,.14),0 14px 40px rgba(0,0,0,.5)}
                50%{box-shadow:0 0 0 1px rgba(255,43,214,.12) inset,0 0 34px rgba(0,240,255,.32),0 14px 40px rgba(0,0,0,.5)}}
"""


def inject_css() -> None:
    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)


def neon_layout(fig, height=320, **kwargs):
    """Transparent, neon-friendly Plotly layout (kwargs override the defaults)."""
    layout = dict(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=height,
        margin=dict(l=10, r=10, t=10, b=10),
        font=dict(family="Rajdhani, Segoe UI, sans-serif", color=C["text"], size=15),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=C["text"])),
        hoverlabel=dict(bgcolor="#0A1633", bordercolor=C["cyan"], font=dict(color="#fff")),
    )
    layout.update(kwargs)
    fig.update_layout(**layout)
    fig.update_xaxes(gridcolor=C["grid"], zeroline=False, linecolor="rgba(0,240,255,.3)", tickfont=dict(color=C["muted"]))
    fig.update_yaxes(gridcolor=C["grid"], zeroline=False, linecolor="rgba(0,240,255,.3)", tickfont=dict(color=C["muted"]))
    return fig


def panel_title(title: str, sub: str = "") -> None:
    html = f'<div class="panel-title">◈ {title}</div>'
    if sub:
        html += f'<div class="panel-sub">{sub}</div>'
    st.markdown(html, unsafe_allow_html=True)


def kpi_card(label: str, value: str, sub: str, accent: str) -> str:
    return (f'<div class="holo-card kpi" style="--accent:{accent}">'
            f'<div class="label">{label}</div><div class="value">{value}</div>'
            f'<div class="sub">{sub}</div><div class="bar"></div></div>')


def insight_card(tag: str, big: str, text: str, accent: str) -> str:
    return (f'<div class="holo-card insight" style="--accent:{accent}">'
            f'<div class="tag">{tag}</div><div class="big">{big}</div><div class="txt">{text}</div></div>')
