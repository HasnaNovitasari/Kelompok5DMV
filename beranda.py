import random

import plotly.graph_objects as go
import streamlit as st

from utils.data import LABEL_USIA, load_raw, pct_stroke
from utils.ui import PLOT_CFG, UNGU, PASTEL, angka, html, icon, kpi, sapaan, seksi

df = load_raw()
n, kasus = len(df), int(df.stroke.sum())
usia_s, usia_n = df.loc[df.stroke == 1, "age"].mean(), df.loc[df.stroke == 0, "age"].mean()
jantung = pct_stroke(df, "heart_disease").set_index("heart_disease").pct
hip = pct_stroke(df, "hypertension").set_index("hypertension").pct

kiri, kanan = st.columns([2.35, 1], gap="large")

with kiri:
    a, b = st.columns([3, 1.2], vertical_alignment="center")
    with a:
        sapaan("Halo! 👋 Yuk kenali stroke lebih dekat", f"<b>{angka(n, 0)} data pasien</b> siap dijelajahi")
    with b:
        st.page_link("views/cek_risiko.py", label="Cek risikomu →", icon=":material/favorite:")

    k = st.columns(4)
    kartu = [
        ("Pasien di data", angka(n, 0), "dari dataset Kaggle", "clipboard", "ungu"),
        ("Kasus stroke", f"{kasus}<small> · {angka(kasus / n * 100)}%</small>", "kelas yang sangat sedikit", "brain", "pink"),
        ("Usia rata-rata", f"{angka(usia_s)}<small> th</small>", f"pasien stroke (lainnya {angka(usia_n)} th)", "oldwoman", "teal"),
        ("Penyakit jantung", f"{angka(jantung[1])}<small>%</small>", f"kena stroke, vs {angka(jantung[0])}% tanpa", "heart", "peach"),
    ]
    for col, kk in zip(k, kartu):
        with col:
            html(kpi(*kk))

    seksi("Topik hari ini", "books")
    t = st.columns(3)
    topik = [
        ("ungu", "brain", "Apa itu stroke?", "Jenis, gejala BE-FAST, dan kenapa tiap menit berharga.", "views/mengenal.py", "Pelajari"),
        ("teal", "chartup", "Faktor pemicu risiko", "Jelajahi faktor dari 5.110 pasien secara interaktif.", "views/faktor.py", "Jelajahi"),
        ("pink", "stethoscope", "Coba cek risikomu", "Isi 10 data, pilih metode, lihat skornya.", "views/cek_risiko.py", "Mulai cek"),
    ]
    for col, (w, ik, jd, ds, pg, tombol) in zip(t, topik):
        with col:
            html(f"""<div class="card topik"><div class="art soft-{w}">{icon(ik, 96)}</div>
<h4>{jd}</h4><p>{ds}</p></div>""")
            st.page_link(pg, label=tombol, icon=":material/arrow_forward:")

    seksi("Risiko stroke per kelompok usia", "chartup")
    g = pct_stroke(df, "kelompok_usia").set_index("kelompok_usia").reindex(LABEL_USIA).reset_index()
    warna = [UNGU if v >= 5 else "#D9D3FB" for v in g.pct]
    fig = go.Figure(go.Bar(x=g.kelompok_usia, y=g.pct, marker=dict(color=warna, cornerradius=10),
                           text=[f"{angka(v)}%" for v in g.pct], textposition="outside",
                           hovertemplate="Usia %{x}<br>%{y:.1f}% stroke<extra></extra>"))
    fig.update_layout(height=290, yaxis=dict(title="% stroke", range=[0, g.pct.max() * 1.25]),
                      xaxis=dict(title="Kelompok usia (tahun)"))
    st.plotly_chart(fig, config=PLOT_CFG, width="stretch", theme=None)
    html(f"""<div class="insight">💡 Hampir semua kasus ada di usia 45 ke atas. Di kelompok <b>60+</b>,
sekitar <b>{angka(g.pct.iloc[-1])}%</b> pasien kena stroke, jauh di atas rata-rata {angka(kasus / n * 100)}%.</div>""")

with kanan:
    html(f"""<div class="panel"><div style="display:flex;justify-content:space-between;align-items:center">
<h3>Kenali gejalanya</h3><span class="chip peach">BE-FAST</span></div>
<div style="text-align:center;margin:.4rem 0 .2rem 0">{icon('doctor', 120)}</div>
<div style="font-size:.85rem;color:#6B6884;text-align:center">Kalau muncul <b>tiba-tiba</b>, segera ke IGD.</div>
<div class="fast"><div class="huruf">B</div><div class="tx"><b>Balance</b><span>Keseimbangan hilang</span></div></div>
<div class="fast"><div class="huruf">E</div><div class="tx"><b>Eyes</b><span>Penglihatan kabur/ganda</span></div></div>
<div class="fast"><div class="huruf">F</div><div class="tx"><b>Face</b><span>Wajah mencong sebelah</span></div></div>
<div class="fast"><div class="huruf">A</div><div class="tx"><b>Arm</b><span>Lengan lemah sebelah</span></div></div>
<div class="fast"><div class="huruf">S</div><div class="tx"><b>Speech</b><span>Bicara pelo/sulit</span></div></div>
<div class="fast" style="background:#6C5CE7;border:none"><div class="huruf" style="background:#fff;color:#6C5CE7">T</div>
<div class="tx"><b style="color:#fff">Time</b><span style="color:#ECE9FF">Waktu sangat berharga!</span></div></div>
</div>""")

    fakta = [
        f"Pasien dengan <b>hipertensi</b> kena stroke {angka(hip[1])}%, sekitar {angka(hip[1] / hip[0])}× lipat dibanding yang tidak ({angka(hip[0])}%).",
        f"Median usia pasien stroke di data ini <b>{df.loc[df.stroke == 1, 'age'].median():.0f} tahun</b>, sedangkan yang tidak stroke {df.loc[df.stroke == 0, 'age'].median():.0f} tahun.",
        f"Median gula darah pasien stroke <b>{angka(df.loc[df.stroke == 1, 'avg_glucose_level'].median())} mg/dL</b>, lebih tinggi dari yang tidak stroke ({angka(df.loc[df.stroke == 0, 'avg_glucose_level'].median())}).",
        f"Kalau model menebak <i>semua</i> pasien tidak stroke, akurasinya sudah <b>{angka(100 - kasus / n * 100)}%</b>. Makanya akurasi saja menyesatkan.",
        f"Ada <b>{int(df.bmi.isna().sum())} data BMI kosong</b>, dan {angka(df.loc[df.bmi.isna(), 'stroke'].mean() * 100)}% di antaranya stroke. Kosongnya data pun bisa jadi informasi.",
        f"Dari {int((df.work_type == 'children').sum())} anak-anak di data, hanya <b>{int(df.loc[df.work_type == 'children', 'stroke'].sum())}</b> yang stroke.",
    ]
    if "fakta" not in st.session_state:
        st.session_state.fakta = 0
    html(f"""<div class="card soft-ungu" style="margin-top:1rem"><div style="display:flex;gap:.6rem;align-items:flex-start">
{icon('bulb', 44)}<div><h4 style="margin-top:0">Tahukah kamu?</h4><p>{fakta[st.session_state.fakta]}</p></div></div></div>""")
    if st.button("Fakta lain", icon=":material/refresh:", width="stretch"):
        st.session_state.fakta = random.choice([i for i in range(len(fakta)) if i != st.session_state.fakta])
        st.rerun()
