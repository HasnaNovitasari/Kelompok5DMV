import streamlit as st

from utils.ui import inject_css

st.set_page_config(page_title="Kenali Stroke", page_icon="🧠", layout="wide", initial_sidebar_state="auto")
inject_css()

halaman = [
    st.Page("views/beranda.py", title="Beranda", icon=":material/home:", default=True),
    st.Page("views/mengenal.py", title="Mengenal Stroke", icon=":material/psychology:"),
    st.Page("views/faktor.py", title="Faktor Risiko", icon=":material/insights:"),
    st.Page("views/cek_risiko.py", title="Cek Risiko", icon=":material/favorite:"),
    st.Page("views/tentang.py", title="Tentang", icon=":material/info:"),
]
nav = st.navigation(halaman)

with st.sidebar:
    from utils.ui import html, icon
    html(f"""<div style="margin:1rem .4rem 0 .4rem;border-radius:20px;padding:.9rem;background:linear-gradient(160deg,#6C5CE7,#9B8CFF);color:#fff">
{icon('ambulance', 42)}<div style="font-weight:800;margin-top:.3rem">Curiga stroke?</div>
<div style="font-size:.8rem;opacity:.92;line-height:1.4">Jangan tunggu gejala hilang. Segera ke IGD atau hubungi <b>119</b>.</div></div>""")

nav.run()
