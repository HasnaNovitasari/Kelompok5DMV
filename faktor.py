import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.data import LABEL, LABEL_USIA, load_raw, pct_stroke
from utils.ui import MERAH, PEACH, PLOT_CFG, TEAL, UNGU, angka, html, insight, sapaan, seksi

df_all = load_raw()
sapaan("Apa yang memperparah risiko? 🔍", "semua grafik dihitung langsung dari data dan ikut filter")

# ---------------------------------------------------------------- filter
with st.container(border=True):
    f1, f2, f3, f4 = st.columns([2.2, 1.3, 1.3, 1], vertical_alignment="bottom")
    usia = f1.slider("Rentang usia", 0, 82, (0, 82), help="Geser untuk fokus ke kelompok usia tertentu")
    jk = f2.pills("Jenis kelamin", ["Laki-laki", "Perempuan"], selection_mode="multi", default=["Laki-laki", "Perempuan"])
    tt = f3.pills("Tempat tinggal", ["Perkotaan", "Pedesaan"], selection_mode="multi", default=["Perkotaan", "Pedesaan"])
    balik = {v: k for k, v in {**LABEL["gender"], **LABEL["Residence_type"]}.items()}
    df = df_all[df_all.age.between(*usia) & df_all.gender.isin([balik[x] for x in jk])
                & df_all.Residence_type.isin([balik[x] for x in tt])]
    base = df.stroke.mean() * 100 if len(df) else 0
    f4.markdown(f"<div style='text-align:right'><span class='chip'>{angka(len(df), 0)} pasien</span><br>"
                f"<span class='chip merah' style='margin-top:.3rem'>{angka(base)}% stroke</span></div>",
                unsafe_allow_html=True)

if len(df) < 30 or df.stroke.sum() == 0:
    st.warning("Data hasil filter terlalu sedikit atau tidak ada kasus stroke. Coba perlebar filternya.")
    st.stop()

# ---------------------------------------------------------------- penjelajah faktor
seksi("Penjelajah faktor", "search")
pilihan = {"Hipertensi": "hypertension", "Penyakit jantung": "heart_disease", "Status menikah": "ever_married",
           "Jenis pekerjaan": "work_type", "Status merokok": "smoking_status", "Tempat tinggal": "Residence_type",
           "Jenis kelamin": "gender"}
p = st.pills("Pilih faktor", list(pilihan), default="Hipertensi", label_visibility="collapsed")
var = pilihan[p or "Hipertensi"]
g = pct_stroke(df[df[var] != "Other"] if var == "gender" else df, var)
g["kat"] = g[var].map(LABEL[var])
g = g.sort_values("pct", ascending=False)
g_ok = g[g.n >= 20]

c1, c2 = st.columns([2.2, 1], gap="large")
with c1:
    warna = [MERAH if i == 0 else "#C9C1FA" for i in range(len(g))]
    fig = go.Figure(go.Bar(x=g.kat, y=g.pct, marker=dict(color=warna, cornerradius=12),
                           text=[f"{angka(v)}%" for v in g.pct], textposition="outside",
                           customdata=np.c_[g.kasus, g.n],
                           hovertemplate="%{x}<br>%{y:.2f}% stroke<br>%{customdata[0]} dari %{customdata[1]} pasien<extra></extra>"))
    fig.add_hline(y=base, line_dash="dot", line_color=UNGU,
                  annotation_text=f"rata-rata {angka(base)}%", annotation_position="top right")
    fig.update_layout(height=320, bargap=0.55 if len(g) <= 3 else 0.35, yaxis=dict(title="% stroke", range=[0, max(g.pct.max(), base) * 1.3]))
    st.plotly_chart(fig, config=PLOT_CFG, width="stretch", theme=None)
with c2:
    if len(g_ok) >= 2 and g_ok.pct.iloc[-1] > 0:
        rasio = g_ok.pct.iloc[0] / g_ok.pct.iloc[-1]
        html(f"""<div class="card soft-pink" style="text-align:center;padding:1.3rem">
<div style="font-size:.85rem;color:#6B6884">Kategori paling berisiko</div>
<h3 style="margin:.3rem 0">{g_ok.kat.iloc[0]}</h3>
<div style="font-size:2.6rem;font-weight:800;color:{MERAH}">×{angka(rasio)}</div>
<div style="font-size:.85rem;color:#6B6884">lebih berisiko dibanding <b>{g_ok.kat.iloc[-1]}</b></div></div>""")
    else:
        html('<div class="card soft-ungu"><p>Rasio tidak bisa dihitung untuk filter ini (ada kategori dengan 0 kasus).</p></div>')
    kecil = g[g.n < 20]
    if len(kecil):
        html(f'<div class="note" style="margin-top:.6rem">Kategori dengan kurang dari 20 pasien '
             f'({", ".join(kecil.kat)}) tidak dipakai menghitung rasio karena terlalu sedikit.</div>')

catatan = {
    "smoking_status": "Mantan perokok terlihat paling berisiko karena rata-ratanya <b>lebih tua</b>. "
                      "Ini efek usia yang ikut terbawa, bukan berarti berhenti merokok itu berbahaya.",
    "ever_married": "Yang pernah menikah lebih berisiko karena rata-rata usianya <b>jauh lebih tua</b>. "
                    "Menikahnya sendiri bukan penyebab.",
    "work_type": "Kategori anak-anak hampir tidak ada kasusnya. Perbedaan antarpekerjaan banyak dipengaruhi usia.",
    "Residence_type": "Perbedaan kota dan desa sangat kecil, jadi faktor ini hampir tidak membedakan risiko.",
    "gender": "Perbedaan laki-laki dan perempuan kecil di data ini.",
}
teks = (f"Di data ini, <b>{g.kat.iloc[0]}</b> paling sering kena stroke ({angka(g.pct.iloc[0])}%), "
        f"sedangkan <b>{g.kat.iloc[-1]}</b> paling jarang ({angka(g.pct.iloc[-1])}%). ")
insight(teks + catatan.get(var, "Faktor ini termasuk yang paling jelas membedakan risiko."))

# ---------------------------------------------------------------- usia
seksi("Usia: faktor paling kuat", "oldwoman")
gu = pct_stroke(df, "kelompok_usia").set_index("kelompok_usia").reindex(LABEL_USIA).dropna().reset_index()
fig = go.Figure(go.Scatter(x=gu.kelompok_usia, y=gu.pct, mode="lines+markers", line=dict(color=UNGU, width=4, shape="spline"),
                           marker=dict(size=11, color="white", line=dict(color=UNGU, width=3)),
                           fill="tozeroy", fillcolor="rgba(108,92,231,.12)",
                           hovertemplate="Usia %{x}<br>%{y:.1f}% stroke<extra></extra>"))
fig.update_layout(height=300, yaxis=dict(title="% stroke", range=[0, gu.pct.max() * 1.2]), xaxis=dict(title="Kelompok usia (tahun)", range=[-0.3, len(gu) - 0.7]), margin=dict(r=30))
st.plotly_chart(fig, config=PLOT_CFG, width="stretch", theme=None)
if len(gu) >= 2:
    puncak = gu.loc[gu.pct.idxmax()]
    insight(f"Risiko terus naik seiring usia. Puncaknya di kelompok <b>{puncak.kelompok_usia}</b> "
            f"dengan <b>{angka(puncak.pct)}%</b> pasien stroke.")

# ---------------------------------------------------------------- gula darah & BMI
seksi("Gula darah & BMI", "candy")
c1, c2 = st.columns(2, gap="large")
d = df.assign(kelas=df.stroke.map({1: "Stroke", 0: "Tidak stroke"}))
for col, v, nm, garis, rng in [(c1, "avg_glucose_level", "Gula darah rata-rata (mg/dL)", [(140, "140: batas tinggi", "top right")], [40, 280]),
                          (c2, "bmi", "BMI", [(25, "25: berlebih", "bottom right"), (30, "30: obesitas", "top right")], [10, 70])]:
    with col:
        fig = px.violin(d.dropna(subset=[v]), x="kelas", y=v, color="kelas", box=True, points=False,
                        color_discrete_map={"Stroke": MERAH, "Tidak stroke": TEAL},
                        category_orders={"kelas": ["Tidak stroke", "Stroke"]})
        for y, t, pos in garis:
            fig.add_hline(y=y, line_dash="dot", line_color="#9A97B0", annotation_text=t,
                          annotation_position=pos, annotation_font_size=11)
        fig.update_layout(height=330, showlegend=False, xaxis_title=None, yaxis=dict(title=None, range=rng),
                          title=dict(text=nm, font=dict(size=14)))
        st.plotly_chart(fig, config=PLOT_CFG, width="stretch", theme=None)
med = d.groupby("kelas")[["avg_glucose_level", "bmi"]].median()
if {"Stroke", "Tidak stroke"} <= set(med.index):
    tinggi = d[d.avg_glucose_level >= 140]
    insight(f"Median gula darah pasien stroke <b>{angka(med.loc['Stroke', 'avg_glucose_level'])}</b> vs "
            f"{angka(med.loc['Tidak stroke', 'avg_glucose_level'])} mg/dL. Pada gula darah ≥140, "
            f"<b>{angka(tinggi.stroke.mean() * 100)}%</b> pasien stroke. BMI bedanya jauh lebih kecil "
            f"({angka(med.loc['Stroke', 'bmi'])} vs {angka(med.loc['Tidak stroke', 'bmi'])}).")

# ---------------------------------------------------------------- kombinasi
seksi("Kalau faktornya menumpuk", "warning")
c1, c2 = st.columns(2, gap="large")
skala = [[0, "#F4F2FF"], [.3, "#D9D3FB"], [.6, "#FFB3B5"], [1, MERAH]]


def heat(tbl, n, xlab, ylab):
    teks = [[f"{angka(tbl.iloc[i, j])}%<br><span style='font-size:10px'>n={int(n.iloc[i, j])}</span>"
             if n.iloc[i, j] > 0 else "–" for j in range(tbl.shape[1])] for i in range(tbl.shape[0])]
    fig = go.Figure(go.Heatmap(z=tbl.values, x=list(tbl.columns), y=list(tbl.index), colorscale=skala,
                               text=teks, texttemplate="%{text}", textfont=dict(size=14), showscale=False,
                               xgap=6, ygap=6, hovertemplate=f"{ylab}: %{{y}}<br>{xlab}: %{{x}}<br>%{{z:.1f}}% stroke<extra></extra>"))
    fig.update_layout(height=300, xaxis=dict(title=xlab, side="top"), yaxis=dict(title=ylab, autorange="reversed"))
    return fig


with c1:
    k = df.assign(H=df.hypertension.map({0: "Tidak", 1: "Ya"}), J=df.heart_disease.map({0: "Tidak", 1: "Ya"}))
    tbl = k.pivot_table(index="H", columns="J", values="stroke", aggfunc="mean").reindex(index=["Tidak", "Ya"], columns=["Tidak", "Ya"]) * 100
    n = k.pivot_table(index="H", columns="J", values="stroke", aggfunc="size").reindex(index=["Tidak", "Ya"], columns=["Tidak", "Ya"]).fillna(0)
    st.plotly_chart(heat(tbl.fillna(0), n, "Penyakit jantung", "Hipertensi"), config=PLOT_CFG, width="stretch", theme=None)
with c2:
    k = df.assign(G=np.where(df.avg_glucose_level >= 140, "Tinggi (≥140)", "Normal (<140)"),
                  U=np.select([df.age < 45, df.age < 60], ["<45", "45–59"], "60+"))
    tbl = k.pivot_table(index="U", columns="G", values="stroke", aggfunc="mean").reindex(index=["<45", "45–59", "60+"], columns=["Normal (<140)", "Tinggi (≥140)"]) * 100
    n = k.pivot_table(index="U", columns="G", values="stroke", aggfunc="size").reindex(index=["<45", "45–59", "60+"], columns=["Normal (<140)", "Tinggi (≥140)"]).fillna(0)
    st.plotly_chart(heat(tbl.fillna(0), n, "Gula darah", "Usia"), config=PLOT_CFG, width="stretch", theme=None)
insight("Makin banyak faktor yang menumpuk, makin pekat warnanya. Kombinasi <b>usia 60+ dengan gula darah tinggi</b> "
        "dan <b>hipertensi sekaligus penyakit jantung</b> adalah kelompok paling berisiko.")

html("""<div class="note" style="margin-top:1.4rem"><b>📌 Catatan membaca data</b><br>
• Data ini observasional, jadi yang terlihat adalah <b>hubungan</b>, bukan sebab-akibat.<br>
• Banyak faktor saling terkait dengan usia (status menikah, pekerjaan, merokok), sehingga perbedaannya sebagian karena usia.<br>
• 1.544 data (30%) status merokoknya "Unknown", dan 201 data BMI kosong (grafik BMI hanya memakai data yang terisi).<br>
• Kasus stroke hanya 249, sehingga persentase pada kelompok kecil bisa berubah banyak hanya karena beberapa pasien.</div>""")
