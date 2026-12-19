import plotly.graph_objects as go
import streamlit as st

from utils.data import IKON_MODEL, URUT_MODEL, load_meta, load_raw
from utils.ui import MERAH, PLOT_CFG, TEAL, UNGU, angka, html, icon, sapaan, seksi

meta = load_meta()[0]
mt = meta["metrik"]
df = load_raw()
sapaan("Tentang dashboard ini 📚", "data, alur singkat, dan performa model")

a, b = st.columns([1.4, 1], gap="large")
with a:
    html(f"""<div class="card soft-ungu" style="padding:1.4rem">{icon('clipboard', 56)}
<h4>Stroke Prediction Dataset (Kaggle)</h4>
<p>{angka(len(df), 0)} pasien, 10 variabel prediktor, 1 target (stroke ya/tidak). Hanya {int(df.stroke.sum())} pasien
({angka(df.stroke.mean() * 100)}%) yang stroke, sehingga datanya sangat timpang.</p>
<div style="display:flex;flex-wrap:wrap;gap:.4rem;margin-top:.8rem">
<span class="chip">Jenis kelamin</span><span class="chip">Usia</span><span class="chip">Hipertensi</span>
<span class="chip">Penyakit jantung</span><span class="chip">Status menikah</span><span class="chip">Pekerjaan</span>
<span class="chip">Tempat tinggal</span><span class="chip">Gula darah</span><span class="chip">BMI</span><span class="chip">Merokok</span></div>
<p style="margin-top:.8rem;font-size:.8rem">Sumber: fedesoriano, <a href="https://www.kaggle.com/datasets/fedesoriano/stroke-prediction-dataset" target="_blank">Stroke Prediction Dataset</a>.
Asal data klinisnya tidak dijelaskan oleh pengunggah, jadi hasilnya dipakai untuk belajar, bukan klinis.</p></div>""")
with b:
    html(f"""<div class="card soft-peach" style="padding:1.4rem">{icon('warning', 56)}<h4>Catatan kualitas data</h4>
<p>• {int(df.bmi.isna().sum())} BMI kosong → diisi median per jenis kelamin × kelompok usia (dari data latih)<br>
• {angka((df.smoking_status == 'Unknown').sum(), 0)} status merokok "Unknown" → dipertahankan sebagai kategori<br>
• 1 data jenis kelamin "Other"<br>• Tidak ada data duplikat</p></div>""")

seksi("Alur singkat", "rocket")
langkah = [("clipboard", "Data", "5.110 pasien, dibagi 80% latih & 20% uji (stratified)"),
           ("sparkles", "Rapikan", "Isi BMI kosong, encoding kategori, scaling untuk LR & KNN"),
           ("target", "Tangani timpang", "Bandingkan SMOTE, Borderline-SMOTE, ADASYN, ROS, class weight"),
           ("robot", "Latih 5 model", "Tuning hyperparameter (PR-AUC) & threshold (F2) dengan 5-fold CV"),
           ("barchart", "Evaluasi", "Uji di 1.022 pasien yang belum pernah dilihat model")]
cols = st.columns(5, gap="small")
for i, (col, (ik, jd, ds)) in enumerate(zip(cols, langkah)):
    with col:
        html(f"""<div class="card langkah">{icon(ik, 56)}<div style="margin-top:.4rem"><span class="no">{i + 1}</span></div>
<h4>{jd}</h4><p style="font-size:.82rem">{ds}</p></div>""")

seksi("Performa di data uji", "barchart")
html("""<p style="color:#6B6884;font-size:.9rem;margin-top:-.3rem">Kami pakai 4 ukuran saja.
<b>Recall</b>: dari semua pasien stroke, berapa yang tertangkap. <b>Precision</b>: dari semua alarm, berapa yang benar stroke.
<b>F2</b>: gabungan keduanya dengan recall dianggap 4× lebih penting, karena melewatkan pasien stroke lebih berbahaya daripada alarm palsu.
<b>PR-AUC</b>: kemampuan model mengurutkan pasien dari yang paling berisiko, tanpa bergantung pada threshold.</p>""")
baris = ""
terbaik = max(URUT_MODEL, key=lambda k: mt[k]["f2"])
for k in URUT_MODEL:
    m = mt[k]
    best = k == terbaik
    baris += f"""<div style="display:grid;grid-template-columns:2.2fr 2fr repeat(4,1fr);gap:.5rem;align-items:center;
padding:.6rem .8rem;border-radius:16px;margin-bottom:.35rem;background:{'#EEEAFE' if best else '#FAFAFE'}">
<div style="display:flex;align-items:center;gap:.6rem">{icon(IKON_MODEL[k], 34)}<b>{m['nama']}</b>
{'<span class="chip" style="background:#6C5CE7;color:#fff">terbaik</span>' if best else ''}</div>
<div style="font-size:.82rem;color:#6B6884">{m['handling']}</div>
<div><b>{angka(m['recall'], 2)}</b></div><div><b>{angka(m['precision'], 3)}</b></div>
<div><b style="color:{UNGU if best else '#2D2A4A'}">{angka(m['f2'], 3)}</b></div><div><b>{angka(m['pr_auc'], 3)}</b></div></div>"""
html(f"""<div class="card"><div style="display:grid;grid-template-columns:2.2fr 2fr repeat(4,1fr);gap:.5rem;padding:0 .8rem .4rem .8rem;
font-size:.8rem;font-weight:700;color:#7A7891"><div>Model</div><div>Penanganan timpang</div><div>Recall</div><div>Precision</div>
<div>F2</div><div>PR-AUC</div></div>{baris}</div>""")

c1, c2 = st.columns([1, 1.3], gap="large", vertical_alignment="center")
with c1:
    pilih = st.segmented_control("Lihat confusion matrix", URUT_MODEL, default=terbaik)
    m = mt[pilih or terbaik]
    z = [[m["tn"], m["fp"]], [m["fn"], m["tp"]]]
    teks = [[f"{m['tn']}<br>benar sehat", f"{m['fp']}<br>alarm palsu"], [f"{m['fn']}<br>terlewat", f"{m['tp']}<br>tertangkap"]]
    fig = go.Figure(go.Heatmap(z=[[0, 1], [2, 3]], x=["Ditebak sehat", "Ditebak stroke"], y=["Sehat", "Stroke"],
                               text=teks, texttemplate="%{text}", textfont=dict(size=15), showscale=False, xgap=8, ygap=8,
                               colorscale=[[0, "#DDF6F3"], [.33, "#FFEFE1"], [.66, "#FFE0E0"], [1, "#D9D3FB"]], hoverinfo="skip"))
    fig.update_layout(height=290, yaxis=dict(autorange="reversed", title="Kenyataan"), xaxis=dict(side="top"))
    st.plotly_chart(fig, config=PLOT_CFG, width="stretch", theme=None)
with c2:
    html(f"""<div class="card soft-teal" style="padding:1.3rem">{icon('forest', 60)}
<h4>Kenapa Random Forest jadi pilihan utama?</h4>
<p>F2-nya paling tinggi ({angka(mt['RF']['f2'], 3)}): dari 50 pasien stroke di data uji, {mt['RF']['tp']} tertangkap,
dengan alarm palsu paling sedikit di antara model yang recall-nya tinggi ({mt['RF']['fp']} dari 972 pasien sehat).
Decision Tree menangkap lebih banyak ({mt['DT']['tp']}), tapi alarm palsunya juga lebih banyak ({mt['DT']['fp']}).</p>
<p style="margin-top:.6rem">Precision semua model masih rendah (12–17%). Artinya model cocok sebagai <b>penyaring awal</b>
untuk menentukan siapa yang perlu diperiksa lebih lanjut, bukan sebagai diagnosis.</p></div>""")

seksi("Tim", "grad")
cols = st.columns(3)
for col, ik in zip(cols, ["woman", "man", "woman"]):
    with col:
        html(f"""<div class="card" style="text-align:center">{icon(ik, 72)}<h4>Nama anggota</h4>
<p>NRP —</p></div>""")
html("""<p style="text-align:center;color:#9A97B0;font-size:.8rem;margin-top:1.2rem">Final Project Data Mining dan Visualisasi B ·
Departemen Statistika ITS · Ikon: Microsoft Fluent Emoji (MIT)</p>""")
