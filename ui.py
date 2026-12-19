"""Komponen tampilan: CSS global, ikon 3D, kartu, KPI, dan template grafik."""
import base64
import re
from datetime import datetime
from functools import lru_cache
from pathlib import Path

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

ASSETS = Path(__file__).resolve().parent.parent / "assets"

# palet utama
UNGU, TEAL, PEACH, PINK, KUNING = "#6C5CE7", "#00B8A9", "#FFB677", "#FF7EB6", "#FFD84D"
MERAH, TEKS, ABU, LATAR = "#E5484D", "#2D2A4A", "#7A7891", "#F4F2FF"
PASTEL = {"ungu": "#EEEAFE", "teal": "#DDF6F3", "peach": "#FFEFE1", "pink": "#FFE6F1", "kuning": "#FFF7D6"}

# template grafik Plotly
pio.templates["stroke"] = go.layout.Template(layout=dict(
    font=dict(family="Plus Jakarta Sans, Poppins, sans-serif", color=TEKS, size=13),
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    colorway=[UNGU, TEAL, PEACH, PINK, KUNING, "#9B8CFF"],
    margin=dict(l=10, r=10, t=30, b=10),
    xaxis=dict(showgrid=False, zeroline=False, linecolor="#E4E1F5", automargin=True),
    yaxis=dict(gridcolor="#EFEDF8", zeroline=False, automargin=True),
    hoverlabel=dict(bgcolor="white", bordercolor="#E4E1F5", font=dict(color=TEKS)),
    legend=dict(orientation="h", y=1.12, x=0, bgcolor="rgba(0,0,0,0)"),
    bargap=0.35, separators=",."))
pio.templates.default = "stroke"
PLOT_CFG = {"displayModeBar": False}


def html(s: str):
    """Tulis HTML tanpa indentasi (supaya markdown tidak menganggapnya blok kode)."""
    st.markdown(re.sub(r"\s*\n\s*", " ", s).strip(), unsafe_allow_html=True)


@lru_cache(maxsize=None)
def icon_src(nama: str) -> str:
    data = (ASSETS / "icons" / f"{nama}.png").read_bytes()
    return "data:image/png;base64," + base64.b64encode(data).decode()


def icon(nama: str, size: int = 48, cls: str = "") -> str:
    return f'<img class="ic {cls}" src="{icon_src(nama)}" width="{size}" height="{size}" alt="">'


def inject_css():
    html(f"<style>:root {{ --brand: url({icon_src('brain')}); }}</style>")
    html("""<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], .stMarkdown, button, input, select, textarea {
  font-family: 'Plus Jakarta Sans', 'Poppins', system-ui, sans-serif !important; }
[data-testid="stAppViewContainer"] {
  background: radial-gradient(1200px 600px at 10% -10%, #E3DDFF 0%, transparent 60%),
              radial-gradient(900px 500px at 110% 10%, #D9F3FF 0%, transparent 55%),
              linear-gradient(180deg, #F1EEFF 0%, #F6F4FF 100%); }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stMainBlockContainer"] {
  background: #FFFFFF; border-radius: 32px; padding: 2.2rem 2.4rem 2.6rem 2.4rem !important;
  margin-top: 1.4rem; margin-bottom: 2rem; max-width: 1280px;
  box-shadow: 0 24px 60px -28px rgba(76, 60, 180, .35); }
[data-testid="stSidebar"] { background: transparent; border: none; }
[data-testid="stSidebar"] > div:first-child {
  background: #FFFFFF; margin: 1.4rem 0 1.4rem 1rem; border-radius: 28px; height: calc(100vh - 2.8rem);
  box-shadow: 0 20px 50px -30px rgba(76, 60, 180, .35); }
[data-testid="stSidebarNav"]::before { content: "Kenali Stroke"; display: block; font-weight: 800; font-size: 1.15rem;
  color: #2D2A4A; padding: .2rem .8rem 1rem 3.6rem; background: var(--brand) no-repeat .8rem 40%/40px 40px; min-height: 40px;
  line-height: 1.2; }
[data-testid="stSidebarNav"] a { border-radius: 14px; padding: .55rem .8rem; margin: .15rem .4rem; }
[data-testid="stSidebarNav"] a span { font-weight: 600; color: #5B5876; }
[data-testid="stSidebarNav"] a[aria-current="page"], [data-testid="stSidebarNav"] a[data-active="true"] {
  background: #6C5CE7 !important; }
[data-testid="stSidebarNav"] a[aria-current="page"] span,
[data-testid="stSidebarNav"] a[data-active="true"] span { color: #fff !important; }
[data-testid="stSidebarNav"] a:hover { background: #EEEAFE; }
h1, h2, h3 { color: #2D2A4A; letter-spacing: -.02em; }
h1 { font-weight: 800 !important; }

/* kartu umum */
.card { background: #fff; border: 1px solid #EFEDF8; border-radius: 24px; padding: 1.1rem 1.25rem;
  box-shadow: 0 10px 30px -24px rgba(45, 42, 74, .35); transition: transform .2s ease, box-shadow .2s ease;
  height: 100%; }
.card:hover { transform: translateY(-3px); box-shadow: 0 18px 36px -22px rgba(76, 60, 180, .45); }
.card h4 { margin: .35rem 0 .25rem 0; font-size: 1.02rem; font-weight: 700; color: #2D2A4A; }
.card p { margin: 0; color: #6B6884; font-size: .9rem; line-height: 1.5; }
.soft-ungu { background: #EEEAFE; border-color: #E2DCFD; }
.soft-teal { background: #DDF6F3; border-color: #C9EFEA; }
.soft-peach { background: #FFEFE1; border-color: #FFE2C8; }
.soft-pink { background: #FFE6F1; border-color: #FFD3E6; }
.soft-kuning { background: #FFF7D6; border-color: #FBEDB4; }
.soft-merah { background: #FFE8E8; border-color: #FFD0D1; }

/* header sapaan */
.hello { display: flex; align-items: center; justify-content: space-between; gap: 1rem; margin-bottom: .6rem; }
.hello .t1 { font-size: 1.85rem; font-weight: 800; color: #2D2A4A; line-height: 1.15; }
.hello .t2 { color: #7A7891; font-size: .95rem; margin-top: .2rem; }
.hello .t2 b { color: #6C5CE7; }
.chip { display: inline-flex; align-items: center; gap: .35rem; background: #F4F2FF; color: #5B4BD6;
  border-radius: 999px; padding: .28rem .75rem; font-size: .8rem; font-weight: 600; }
.chip.merah { background: #FFE8E8; color: #C4373C; } .chip.teal { background: #DDF6F3; color: #00897D; }
.chip.peach { background: #FFEFE1; color: #C96B1C; }

/* KPI */
.kpi { min-height: 150px; border-radius: 24px; padding: 1rem 1.15rem; position: relative; overflow: hidden; height: 100%;
  transition: transform .2s ease; }
.kpi:hover { transform: translateY(-3px); }
.kpi .lbl { padding-right: 48px; font-size: .85rem; font-weight: 600; color: #4E4B66; }
.kpi .val { font-size: 2.1rem; font-weight: 800; color: #2D2A4A; margin-top: .35rem; line-height: 1;
  animation: naik .7s ease both; }
.kpi .val small { font-size: 1rem; font-weight: 700; color: #6B6884; }
.kpi .sub { font-size: .78rem; color: #6B6884; margin-top: .35rem; }
.kpi .ic { position: absolute; right: .7rem; top: .7rem; }
@keyframes naik { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }

/* kartu topik berilustrasi */
.topik { border-radius: 26px; padding: 1.1rem; height: 100%; display: flex; flex-direction: column; }
.topik h4 { min-height: 2.6em; } .topik p { min-height: 3em; }
.topik .art { border-radius: 20px; height: 130px; display: flex; align-items: center; justify-content: center;
  margin-bottom: .8rem; }
.topik .art .ic { filter: drop-shadow(0 12px 14px rgba(0,0,0,.15)); transition: transform .3s ease; }
.topik:hover .art .ic { transform: scale(1.08) rotate(-4deg); }

/* panel kanan */
.panel { border-radius: 28px; padding: 1.2rem; background: linear-gradient(180deg, #FFF7D6 0%, #FFFDF3 100%);
  border: 1px solid #FBEDB4; }
.panel h3 { margin: 0 0 .2rem 0; font-size: 1.15rem; }
.fast { display: flex; align-items: center; gap: .7rem; background: #fff; border-radius: 16px;
  padding: .5rem .7rem; margin-top: .5rem; border: 1px solid #F3ECCB; }
.fast .huruf { width: 34px; height: 34px; border-radius: 11px; background: #6C5CE7; color: #fff; font-weight: 800;
  display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.fast .tx b { display: block; font-size: .88rem; color: #2D2A4A; } .fast .tx span { font-size: .78rem; color: #6B6884; }

/* flip card BE-FAST */
.flip { perspective: 900px; height: 190px; }
.flip .in { position: relative; width: 100%; height: 100%; transition: transform .6s; transform-style: preserve-3d; }
.flip:hover .in { transform: rotateY(180deg); }
.flip .fr, .flip .bk { position: absolute; inset: 0; backface-visibility: hidden; border-radius: 22px;
  display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; padding: .9rem; }
.flip .bk { transform: rotateY(180deg); background: #6C5CE7; color: #fff; }
.flip .bk p { color: #fff; font-size: .86rem; } .flip .bk b { font-size: 1rem; margin-bottom: .3rem; }
.flip .big { font-size: 2rem; font-weight: 800; color: #6C5CE7; line-height: 1; }

/* hasil cek */
.hasil { border-radius: 26px; padding: 1.2rem 1.3rem; }
.hasil .judul { font-size: 1.35rem; font-weight: 800; }
.note { background: #F8F7FF; border: 1px dashed #D9D3FB; border-radius: 18px; padding: .8rem 1rem;
  color: #5B5876; font-size: .86rem; }
.disclaimer { background: #FFF4E5; border: 1px solid #FFE0B8; border-radius: 16px; padding: .7rem 1rem;
  font-size: .84rem; color: #8A5A1C; }
.insight { background: #F4F2FF; border-radius: 14px; padding: .6rem .9rem; font-size: .88rem; color: #4E4B66;
  margin-top: -.3rem; }
.insight b { color: #5B4BD6; }
.seksi { font-size: 1.2rem; font-weight: 800; color: #2D2A4A; margin: 1.4rem 0 .6rem 0; display: flex;
  align-items: center; gap: .5rem; }
.langkah { text-align: center; }
.langkah .no { width: 30px; height: 30px; border-radius: 50%; background: #6C5CE7; color: #fff; font-weight: 800;
  display: inline-flex; align-items: center; justify-content: center; font-size: .85rem; }

/* widget */
div[data-testid="stSegmentedControl"] button, div[data-testid="stPills"] button { border-radius: 999px !important; }
.stButton > button, .stFormSubmitButton > button { border-radius: 999px; font-weight: 700; padding: .5rem 1.2rem; }
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {
  background: #6C5CE7; border-color: #6C5CE7; box-shadow: 0 10px 20px -12px rgba(108, 92, 231, .8); }
[data-testid="stPageLink"] a { background: #2D2A4A; border-radius: 999px; padding: .35rem 1rem; }
[data-testid="stPageLink"] a span, [data-testid="stPageLink"] a p { color: #fff !important; font-weight: 700; }
[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 24px !important; }
[data-testid="stExpander"] details { border-radius: 18px; border-color: #EFEDF8; }
.stTabs [data-baseweb="tab-list"] { gap: .4rem; }
.stTabs [data-baseweb="tab"] { border-radius: 999px; padding: .3rem 1rem; background: #F4F2FF; }
.stTabs [aria-selected="true"] { background: #6C5CE7 !important; color: #fff !important; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none; }
@media (max-width: 760px) {
  [data-testid="stMainBlockContainer"] { padding: 1.2rem 1rem !important; border-radius: 22px; }
  .hello .t1 { font-size: 1.4rem; } }
</style>""")


def sapaan(judul: str, sub: str):
    bulan = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September",
             "Oktober", "November", "Desember"]
    t = datetime.now()
    tgl = f"{t.day} {bulan[t.month - 1]} {t.year}"
    html(f"""<div class="hello"><div><div class="t1">{judul}</div>
<div class="t2">{tgl} · {sub}</div></div></div>""")


def kpi(label, nilai, sub, ikon, warna):
    return f"""<div class="kpi soft-{warna}">{icon(ikon, 46)}<div class="lbl">{label}</div>
<div class="val">{nilai}</div><div class="sub">{sub}</div></div>"""


def seksi(judul, ikon=None):
    html(f'<div class="seksi">{icon(ikon, 30) if ikon else ""}{judul}</div>')


def insight(teks):
    html(f'<div class="insight">💡 {teks}</div>')


def angka(x, d=1):
    """Format angka gaya Indonesia (koma desimal, titik ribuan)."""
    s = f"{x:,.{d}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")
