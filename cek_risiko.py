import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.data import (DESK_MODEL, IKON_MODEL, LABEL, URUT_MODEL, bmi_median, jalur_dt, kontribusi, load_meta, nilai_acuan,
                        skor, tetangga_knn, threshold)
from utils.ui import MERAH, PLOT_CFG, TEAL, UNGU, angka, html, icon, sapaan, seksi

meta = load_meta()[0]["metrik"]
PILIHAN = ["LR", "DT", "RF", "KNN", "XGB"]  # urutan tombol metode
sapaan("Cek Risiko Stroke 🩺", "isi 10 data, pilih metode, lalu lihat skornya")
html("""<div class="disclaimer">⚠️ Ini alat edukasi dari tugas kuliah, <b>bukan alat diagnosis</b>.
Hasilnya tidak menggantikan pemeriksaan dokter.</div>""")
st.write("")


def pilih(label, var, **kw):
    m = LABEL[var]
    return st.selectbox(label, list(m), format_func=m.get, **kw)


kiri, kanan = st.columns([1.05, 1.25], gap="large")

# ---------------------------------------------------------------- form
with kiri:
    with st.container(border=True):
        html(f'<div class="seksi" style="margin-top:0">{icon("clipboard", 30)}Data diri</div>')
        if True:
            a, b = st.columns(2)
            gender = a.radio("1 · Jenis kelamin", ["Male", "Female"], format_func=LABEL["gender"].get, horizontal=True)
            age = b.number_input("2 · Usia (tahun)", 1, 100, 55, help="Data latih berisi usia 0,08–82 tahun")
            a, b = st.columns(2)
            hyp = a.radio("3 · Riwayat hipertensi", [0, 1], format_func={0: "Tidak", 1: "Ya"}.get, horizontal=True)
            hd = b.radio("4 · Riwayat penyakit jantung", [0, 1], format_func={0: "Tidak", 1: "Ya"}.get, horizontal=True)
            a, b = st.columns(2)
            married = a.radio("5 · Pernah menikah", ["Yes", "No"], format_func={"Yes": "Ya", "No": "Tidak"}.get, horizontal=True)
            res = b.radio("7 · Tempat tinggal", ["Urban", "Rural"], format_func=LABEL["Residence_type"].get, horizontal=True)
            work = pilih("6 · Jenis pekerjaan", "work_type")
            glu = st.slider("8 · Rata-rata gula darah (mg/dL)", 55, 272, 100,
                            help="Normal saat puasa umumnya di bawah 100 mg/dL. Data latih berkisar 55–272.")
            cara = st.segmented_control("9 · BMI", ["Ketik BMI", "Hitung dari tinggi & berat", "Tidak tahu"],
                                        default="Hitung dari tinggi & berat")
            a, b, c = st.columns(3)
            bmi_in = a.number_input("BMI", 10.0, 98.0, 24.0, step=0.1, disabled=cara != "Ketik BMI")
            tinggi = b.number_input("Tinggi (cm)", 50, 220, 160, disabled=cara != "Hitung dari tinggi & berat")
            berat = c.number_input("Berat (kg)", 5, 250, 62, disabled=cara != "Hitung dari tinggi & berat")
            smoke = pilih("10 · Status merokok", "smoking_status")

            st.markdown("**Pilih metode klasifikasi**")
            model = st.segmented_control("Metode", PILIHAN, default="RF", label_visibility="collapsed",
                                         format_func=lambda k: meta[k]["nama"])
            kirim = st.button("Cek sekarang", type="primary", width="stretch", icon=":material/favorite:")

    if kirim:
        if cara == "Ketik BMI":
            bmi, ket_bmi = float(bmi_in), "diketik"
        elif cara == "Tidak tahu":
            bmi, ket_bmi = bmi_median(gender, age), "diisi median kelompok jenis kelamin × usia"
        else:
            bmi, ket_bmi = berat / (tinggi / 100) ** 2, f"dari {tinggi} cm & {berat} kg"
        st.session_state.cek = dict(x=dict(gender=gender, age=float(age), hypertension=hyp, heart_disease=hd,
                                           ever_married=married, work_type=work, Residence_type=res,
                                           avg_glucose_level=float(glu), bmi=float(bmi), smoking_status=smoke),
                                    model=model or "RF", ket_bmi=ket_bmi,
                                    run=st.session_state.get("cek", {}).get("run", 0) + 1)

# ---------------------------------------------------------------- hasil
with kanan:
    if "cek" not in st.session_state:
        html(f"""<div class="card soft-ungu" style="text-align:center;padding:2.5rem 1.5rem">{icon('stethoscope', 130)}
<h3>Hasilnya muncul di sini</h3><p>Isi data di samping, pilih salah satu dari 5 metode, lalu tekan <b>Cek sekarang</b>.</p></div>""")
        seksi("Kenalan dengan 5 metodenya", "robot")
        for k in PILIHAN:
            html(f"""<div class="card" style="display:flex;gap:.8rem;align-items:center;margin-bottom:.5rem;padding:.7rem 1rem">
{icon(IKON_MODEL[k], 44)}<div><h4 style="margin:0">{meta[k]['nama']}</h4><p>{DESK_MODEL[k]}</p></div></div>""")
        st.stop()

    cek = st.session_state.cek
    x, kode = cek["x"], cek["model"]
    m = meta[kode]
    if x["age"] > 82:
        st.warning("Usia di atas 82 tahun berada di luar rentang data latih, jadi hasilnya kurang bisa dipercaya.")
    if not 10 <= x["bmi"] <= 98:
        st.warning(f"BMI {angka(x['bmi'])} di luar rentang data latih (10–98). Cek lagi tinggi dan beratnya.")

    s = float(skor(kode, pd.DataFrame([x]))[0])
    thr = m["threshold"]
    tinggi_risiko = s >= thr
    warna = MERAH if tinggi_risiko else TEAL

    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=s * 100, number=dict(suffix="%", font=dict(size=44, color=warna)),
        gauge=dict(axis=dict(range=[0, 100], ticksuffix="%", tickcolor="#C9C5DD"), bar=dict(color=warna, thickness=.32),
                   bgcolor="#F4F2FF", borderwidth=0,
                   steps=[dict(range=[0, thr * 100], color="#E6F7F5"), dict(range=[thr * 100, 100], color="#FFECEC")],
                   threshold=dict(line=dict(color="#2D2A4A", width=4), thickness=.9, value=thr * 100))))
    fig.update_layout(height=250, margin=dict(l=40, r=40, t=30, b=0), separators=",.")

    with st.container(border=True):
        a, b = st.columns([1.15, 1], vertical_alignment="center")
        with a:
            st.plotly_chart(fig, config=PLOT_CFG, width="stretch", theme=None)
        with b:
            if tinggi_risiko:
                html(f"""<span class="chip merah">{icon(IKON_MODEL[kode], 20)} {m['nama']}</span>
<div class="judul" style="font-size:1.4rem;font-weight:800;color:{MERAH};margin:.5rem 0 .2rem 0">Perlu perhatian</div>
<p style="color:#6B6884;font-size:.9rem">Skornya melewati batas model ({angka(thr * 100)}%). Sebaiknya periksakan
tekanan darah, gula darah, dan kondisi jantung ke dokter.</p>""")
            else:
                html(f"""<span class="chip teal">{icon(IKON_MODEL[kode], 20)} {m['nama']}</span>
<div class="judul" style="font-size:1.4rem;font-weight:800;color:{TEAL};margin:.5rem 0 .2rem 0">Risiko rendah</div>
<p style="color:#6B6884;font-size:.9rem">Skornya di bawah batas model ({angka(thr * 100)}%). Tetap jaga pola hidup
dan cek kesehatan rutin, ya.</p>""")
        if kode == "DT":
            alasan = (f"Decision Tree dilatih tanpa penanganan data timpang, tapi batasnya diturunkan jadi {angka(thr * 100)}% "
                      "supaya peka mendeteksi stroke. Jadi skor kecil pun sudah bisa memicu peringatan.")
        else:
            alasan = (f"Model dilatih agar peka mendeteksi stroke (penanganan data timpang: {m['handling']}), "
                      "jadi skornya cenderung lebih tinggi dari risiko sebenarnya.")
        html(f"""<div class="note">ℹ️ Ini <b>skor model</b>, bukan peluang sebenarnya. {alasan} Sebagai pembanding,
pasien stroke di data hanya 4,9%. BMI yang dipakai: <b>{angka(x['bmi'])}</b> ({cek['ket_bmi']}).</div>""")

    # ---- penjelasan
    seksi("Kenapa hasilnya begini?", "bulb")
    if kode == "DT":
        langkah = jalur_dt(x)
        isi = "".join(f'<div class="fast"><div class="huruf">{i + 1}</div><div class="tx"><span style="color:#2D2A4A;font-size:.88rem">{t}</span></div></div>'
                      for i, t in enumerate(langkah))
        html(f'<div class="card soft-kuning"><p>Jalur aturan yang dilewati datamu di pohon keputusan:</p>{isi}</div>')
    if kode == "KNN":
        k_s, k_n = tetangga_knn(x)
        html(f"""<div class="card soft-kuning" style="display:flex;gap:1rem;align-items:center">{icon('people', 64)}
<p>Dari <b>{k_n} data paling mirip</b> denganmu di data latih, <b>{k_s}</b> di antaranya stroke. Data latih KNN sudah
ditambah data tiruan Borderline-SMOTE, jadi proporsinya lebih tinggi dari aslinya. Tetangga yang lebih dekat juga diberi
bobot lebih besar.</p></div>""")
        st.write("")

    kb = kontribusi(kode, x)
    kb = kb[kb.delta.abs() >= 0.0005]
    if len(kb):
        kb = kb.head(8).iloc[::-1]
        fig = go.Figure(go.Bar(x=kb.delta * 100, y=kb.label, orientation="h",
                               marker=dict(color=[MERAH if v > 0 else TEAL for v in kb.delta], cornerradius=8),
                               text=[f"{'+' if v > 0 else ''}{angka(v * 100)}" for v in kb.delta], textposition="outside",
                               hovertemplate="%{y}<br>%{x:+.1f} poin<extra></extra>", cliponaxis=False))
        lim = max(abs(kb.delta).max() * 100 * 1.35, 2)
        fig.update_layout(height=max(150, 70 + 38 * len(kb)), xaxis=dict(title="Pengaruh ke skor (poin %)", range=[-lim, lim],
                          zeroline=True, zerolinecolor="#C9C5DD"), yaxis=dict(automargin=True), margin=dict(l=10, r=30, t=10, b=10))
        st.plotly_chart(fig, config=PLOT_CFG, width="stretch", theme=None)
        ref = nilai_acuan()
        html(f"""<div class="insight">💡 Tiap batang menunjukkan berapa poin skor akan berubah kalau faktor itu diganti
ke nilai yang umum di data (usia {ref['age']:.0f} th, gula {ref['avg_glucose_level']:.0f} mg/dL, BMI {angka(ref['bmi'])},
tanpa hipertensi/penyakit jantung, {LABEL['smoking_status'][ref['smoking_status']].lower()} merokok, dst.).
<b style="color:#E5484D">Merah</b> = menaikkan skormu, <b style="color:#00897D">hijau</b> = menurunkan.</div>""")
    else:
        st.caption("Mengganti satu faktor saja ke nilai umum tidak mengubah skor model ini, jadi tidak ada faktor yang menonjol.")

    # ---- simulasi bagaimana kalau
    seksi("Bagaimana kalau…?", "sparkles")
    with st.container(border=True):
        a, b = st.columns(2)
        g2 = a.slider("Gula darah (mg/dL)", 55, 272, int(round(x["avg_glucose_level"])), key=f"sim_glu_{cek['run']}")
        b2 = b.slider("BMI", 10.0, 60.0, float(min(max(round(x["bmi"], 1), 10.0), 60.0)), step=0.1, key=f"sim_bmi_{cek['run']}")
        a, b = st.columns(2)
        h2 = a.toggle("Hipertensi", value=bool(x["hypertension"]), key=f"sim_hyp_{cek['run']}")
        r2 = b.selectbox("Status merokok", list(LABEL["smoking_status"]), format_func=LABEL["smoking_status"].get,
                         index=list(LABEL["smoking_status"]).index(x["smoking_status"]), key=f"sim_smoke_{cek['run']}")
        z = dict(x, avg_glucose_level=float(g2), bmi=float(b2), hypertension=int(h2), smoking_status=r2)
        s2 = float(skor(kode, pd.DataFrame([z]))[0])
        d = (s2 - s) * 100
        c = MERAH if s2 >= thr else TEAL
        html(f"""<div style="display:flex;align-items:center;gap:1rem;flex-wrap:wrap">
<div><span style="color:#6B6884;font-size:.85rem">Skor awal</span><div style="font-size:1.6rem;font-weight:800">{angka(s * 100)}%</div></div>
<div style="font-size:1.5rem;color:#9A97B0">→</div>
<div><span style="color:#6B6884;font-size:.85rem">Skor simulasi</span><div style="font-size:1.6rem;font-weight:800;color:{c}">{angka(s2 * 100)}%</div></div>
<span class="chip {'merah' if d > 0 else 'teal'}">{'+' if d > 0 else ''}{angka(d)} poin</span>
<span class="chip">{'Perlu perhatian' if s2 >= thr else 'Risiko rendah'}</span></div>""")

    # ---- bandingkan semua metode
    if st.toggle("Bandingkan semua metode untuk data yang sama", key="banding"):
        X1 = pd.DataFrame([x])
        rows = []
        for k in PILIHAN:
            sk, th = float(skor(k, X1)[0]), threshold(k)
            rows.append((k, meta[k]["nama"], sk, th, sk >= th))
        isi = ""
        for k, nm, sk, th, hit in rows:
            c = MERAH if hit else TEAL
            isi += f"""<div style="display:grid;grid-template-columns:34px 1.3fr 2fr 1fr;gap:.6rem;align-items:center;padding:.45rem 0;border-bottom:1px solid #F1EFF9">
{icon(IKON_MODEL[k], 30)}<div style="font-weight:700;font-size:.9rem">{nm}</div>
<div style="position:relative;height:12px;background:#F4F2FF;border-radius:99px">
<div style="width:{sk * 100:.1f}%;height:12px;background:{c};border-radius:99px"></div>
<div style="position:absolute;left:{th * 100:.1f}%;top:-4px;width:3px;height:20px;background:#2D2A4A;border-radius:2px"></div></div>
<div style="font-size:.85rem"><b style="color:{c}">{angka(sk * 100)}%</b> · {'Perhatian' if hit else 'Rendah'}</div></div>"""
        html(f'<div class="card">{isi}<p style="margin-top:.6rem;font-size:.8rem">Garis hitam = batas (threshold) tiap model. '
             f'Skor antarmodel tidak bisa dibandingkan langsung karena tiap model punya skala dan batas sendiri; '
             f'yang dibandingkan adalah keputusannya.</p></div>')

    # ---- kartu profil model
    seksi("Profil model yang dipakai", IKON_MODEL[kode])
    k = st.columns(4)
    for col, (lbl, v, w) in zip(k, [("Recall", m["recall"], "teal"), ("Precision", m["precision"], "peach"),
                                    ("F2", m["f2"], "ungu"), ("PR-AUC", m["pr_auc"], "pink")]):
        col.markdown(f'<div class="kpi soft-{w}" style="padding:.8rem;min-height:0"><div class="lbl" style="padding-right:0">{lbl}</div>'
                     f'<div class="val" style="font-size:1.6rem">{angka(v, 3)}</div></div>', unsafe_allow_html=True)
    html(f"""<p style="font-size:.85rem;color:#6B6884;margin-top:.6rem">{DESK_MODEL[kode]} Penanganan data timpang:
<b>{m['handling']}</b> · threshold <b>{angka(thr, 3)}</b>. Di data uji (50 pasien stroke), model ini menangkap
<b>{m['tp']}</b> kasus dan melewatkan <b>{m['fn']}</b>, dengan <b>{m['fp']}</b> alarm palsu dari 972 pasien sehat.</p>""")
