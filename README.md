# Kenali Stroke — Dashboard Interaktif

Dashboard Streamlit untuk Final Project Data Mining dan Visualisasi B (Statistika ITS).
Isinya edukasi stroke, eksplorasi faktor risiko dari Stroke Prediction Dataset (Kaggle),
dan halaman cek risiko dengan 5 pilihan metode klasifikasi.

## Menjalankan di laptop

```bash
pip install -r requirements.txt
streamlit run app.py
```

Model sudah tersedia di folder `models/`. Kalau ingin melatih ulang (misalnya setelah
mengganti versi library), jalankan `python train.py`. Skrip ini mencetak metrik data uji;
angkanya harus sama dengan notebook:

| Model | Recall | Precision | F2 | PR-AUC |
|---|---|---|---|---|
| Random Forest (class weight) | 0,78 | 0,173 | 0,458 | 0,236 |
| Decision Tree (baseline) | 0,84 | 0,146 | 0,431 | 0,182 |
| Regresi Logistik (SMOTE) | 0,76 | 0,154 | 0,425 | 0,270 |
| KNN (Borderline-SMOTE) | 0,68 | 0,129 | 0,366 | 0,134 |
| XGBoost (scale_pos_weight) | 0,80 | 0,116 | 0,367 | 0,220 |

## Deploy ke Streamlit Community Cloud

1. Upload seluruh folder ini ke repository GitHub (termasuk `models/` dan `data/`).
2. Di share.streamlit.io pilih **Create app**, arahkan ke repository, main file `app.py`.
3. Di *Advanced settings* pilih Python 3.12 atau lebih baru.

## Struktur

```
app.py            navigasi & CSS
train.py          melatih 5 model akhir
views/            beranda, mengenal, faktor, cek_risiko, tentang
utils/ui.py       gaya, kartu, ikon, template grafik
utils/data.py     data, prediksi, penjelasan hasil
models/           model .joblib, median BMI, metrik
data/             dataset asli
assets/icons/     ikon 3D Fluent Emoji
```

Nama dan NRP anggota tim diisi di `views/tentang.py` (bagian "Tim").
