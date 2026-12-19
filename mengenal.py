import streamlit as st

from utils.ui import html, icon, sapaan, seksi

sapaan("Mengenal Stroke 🧠", "kenali, cegah, dan bertindak cepat")

a, b = st.columns([1.6, 1], gap="large", vertical_alignment="center")
with a:
    html("""<div class="card soft-ungu" style="padding:1.5rem">
<span class="chip">Apa itu stroke?</span>
<h2 style="margin:.6rem 0 .4rem 0">Saat aliran darah ke otak terganggu</h2>
<p style="font-size:1rem">Otak butuh pasokan oksigen dan nutrisi dari darah terus-menerus. Kalau alirannya tersumbat
atau pembuluhnya pecah, sel otak mulai rusak dan mati. Akibatnya bisa berupa kelumpuhan, gangguan bicara,
sampai kematian.</p>
<div style="display:flex;gap:.6rem;flex-wrap:wrap;margin-top:1rem">
<span class="chip merah">± 1,9 juta sel otak bisa mati per menit</span>
<span class="chip teal">± 90% stroke bisa dicegah</span></div>
<p style="font-size:.75rem;margin-top:.6rem">Sumber angka: Kementerian Kesehatan RI (2024).</p></div>""")
with b:
    html(f"""<div style="text-align:center">{icon('brain', 210)}</div>""")

seksi("Dua jenis utama", "microscope")
c1, c2 = st.columns(2, gap="medium")
with c1:
    html(f"""<div class="card soft-teal" style="display:flex;gap:1rem;align-items:center">{icon('blood', 84)}
<div><span class="chip teal">± 85% kasus</span><h4>Stroke iskemik (sumbatan)</h4>
<p>Pembuluh darah ke otak tersumbat gumpalan darah atau timbunan lemak, jadi bagian otak tidak kebagian darah.
Ini jenis yang paling sering.</p></div></div>""")
with c2:
    html(f"""<div class="card soft-pink" style="display:flex;gap:1rem;align-items:center">{icon('warning', 84)}
<div><span class="chip merah">± 15% kasus</span><h4>Stroke hemoragik (perdarahan)</h4>
<p>Pembuluh darah di otak pecah dan darahnya merembes ke jaringan otak. Sering berkaitan dengan tekanan darah tinggi.</p></div></div>""")
html("""<div class="note" style="margin-top:.8rem">Ada juga <b>TIA (transient ischemic attack)</b> atau "stroke ringan":
gejalanya sama tapi hilang dalam kurang dari 24 jam. TIA tetap tanda bahaya dan perlu diperiksa.</div>""")

seksi("Gejala BE-FAST — arahkan kursor ke kartu", "eyes")
gejala = [("B", "walking", "Balance", "Tiba-tiba hilang keseimbangan, pusing berputar, sulit berjalan."),
          ("E", "eyes", "Eyes", "Penglihatan mendadak kabur, ganda, atau hilang di satu/kedua mata."),
          ("F", "face", "Face", "Minta tersenyum. Apakah satu sisi wajah turun atau mencong?"),
          ("A", "arm", "Arm", "Minta angkat kedua lengan. Apakah satu lengan lemah atau turun?"),
          ("S", "speech", "Speech", "Bicara pelo, sulit dipahami, atau tidak bisa bicara."),
          ("T", "alarm", "Time", "Catat jam mulai gejala dan segera ke IGD. Jangan menunggu.")]
cols = st.columns(6, gap="small")
for col, (h, ik, en, ds) in zip(cols, gejala):
    with col:
        html(f"""<div class="flip"><div class="in"><div class="fr soft-ungu">{icon(ik, 70)}
<div class="big" style="margin-top:.4rem">{h}</div><div style="font-weight:700;color:#4E4B66">{en}</div></div>
<div class="bk"><b>{en}</b><p>{ds}</p></div></div></div>""")
html("""<div class="note" style="margin-top:.8rem">Kemenkes RI juga mengenalkan slogan <b>SeGeRa Ke RS</b> dengan tanda yang mirip:
senyum tidak simetris, gerak tubuh melemah tiba-tiba, bicara pelo, kebas di satu sisi tubuh, pandangan kabur,
dan sakit kepala hebat mendadak.</div>""")

seksi("Faktor risiko", "target")
c1, c2 = st.columns(2, gap="medium")
with c1:
    html(f"""<div class="card"><h4>🔒 Tidak bisa diubah</h4><p>Tetap perlu diketahui supaya lebih waspada.</p>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:.6rem;margin-top:.8rem">
<div class="card soft-peach" style="text-align:center">{icon('oldman', 56)}<h4>Usia</h4><p>Risiko naik tajam setelah 55–60 tahun</p></div>
<div class="card soft-peach" style="text-align:center">{icon('people', 56)}<h4>Riwayat keluarga</h4><p>Ada keluarga yang pernah stroke</p></div>
</div></div>""")
with c2:
    item = [("heart", "Hipertensi"), ("candy", "Diabetes / gula darah tinggi"), ("pill", "Kolesterol & penyakit jantung"),
            ("cigarette", "Merokok"), ("burger", "Pola makan & obesitas"), ("sleep", "Kurang gerak & stres")]
    sel = "".join(f'<div class="card soft-teal" style="text-align:center;padding:.7rem">{icon(i, 46)}'
                  f'<p style="font-weight:600;color:#2D2A4A;margin-top:.3rem">{t}</p></div>' for i, t in item)
    html(f"""<div class="card"><h4>✅ Bisa dikendalikan</h4><p>Di sinilah pencegahan bekerja.</p>
<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:.6rem;margin-top:.8rem">{sel}</div></div>""")

seksi("Yang bisa kamu lakukan: CERDIK", "shield")
cerdik = [("C", "stethoscope", "Cek kesehatan rutin", "Tekanan darah, gula, kolesterol"),
          ("E", "cigarette", "Enyahkan asap rokok", "Berhenti merokok & hindari asapnya"),
          ("R", "running", "Rajin aktivitas fisik", "Minimal 30 menit, 5× seminggu"),
          ("D", "veg", "Diet seimbang", "Kurangi garam, gula, dan lemak"),
          ("I", "sleep", "Istirahat cukup", "Tidur yang berkualitas"),
          ("K", "sparkles", "Kelola stres", "Cari cara sehat untuk rileks")]
cols = st.columns(6, gap="small")
for col, (h, ik, jd, ds) in zip(cols, cerdik):
    with col:
        html(f"""<div class="card" style="text-align:center;padding:.9rem .6rem">{icon(ik, 58)}
<div class="big" style="font-size:1.4rem;font-weight:800;color:#6C5CE7;margin-top:.3rem">{h}</div>
<h4 style="font-size:.9rem">{jd}</h4><p style="font-size:.8rem">{ds}</p></div>""")

html("""<div class="note" style="margin-top:1.6rem"><b>Sumber:</b>
<a href="https://www.kemkes.go.id/id/cegah-stroke-dengan-aktivitas-fisik" target="_blank">Kemenkes RI — Cegah Stroke dengan Aktivitas Fisik (2024)</a> ·
<a href="https://www.stroke.org/en/fast" target="_blank">American Stroke Association — B.E. F.A.S.T.</a> ·
<a href="https://www.nhs.uk/conditions/stroke/" target="_blank">NHS — Stroke</a> ·
<a href="https://www.bhf.org.uk/informationsupport/conditions/stroke" target="_blank">British Heart Foundation — Stroke</a>.
Halaman ini untuk edukasi, bukan pengganti saran dokter.</div>""")
