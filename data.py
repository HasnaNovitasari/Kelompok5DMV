"""Memuat data & model, label Bahasa Indonesia, prediksi, dan penjelasan hasil."""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st
from pathlib import Path

BASE = Path(__file__).resolve().parent
BATAS_USIA = [0, 2, 5, 12, 18, 30, 45, 60, float("inf")]
LABEL_USIA = ["0 - <2", "2 - <5", "5 - <12", "12 - <18", "18 - <30", "30 - <45", "45 - <60", "60+"]
URUT_MODEL = ["RF", "DT", "LR", "KNN", "XGB"]
KOLOM = ["gender", "age", "hypertension", "heart_disease", "ever_married", "work_type",
         "Residence_type", "avg_glucose_level", "bmi", "smoking_status"]

# label tampilan untuk nilai asli dataset
LABEL = {
    "gender": {"Male": "Laki-laki", "Female": "Perempuan", "Other": "Lainnya"},
    "ever_married": {"Yes": "Pernah menikah", "No": "Belum menikah"},
    "work_type": {"Private": "Swasta", "Self-employed": "Wiraswasta", "Govt_job": "PNS/ASN",
                  "children": "Anak-anak", "Never_worked": "Belum pernah bekerja"},
    "Residence_type": {"Urban": "Perkotaan", "Rural": "Pedesaan"},
    "smoking_status": {"never smoked": "Tidak pernah", "formerly smoked": "Mantan perokok",
                       "smokes": "Perokok aktif", "Unknown": "Tidak diketahui"},
    "hypertension": {1: "Hipertensi", 0: "Tanpa hipertensi"},
    "heart_disease": {1: "Penyakit jantung", 0: "Tanpa penyakit jantung"},
}
NAMA_VAR = {"gender": "Jenis kelamin", "age": "Usia", "hypertension": "Hipertensi",
            "heart_disease": "Penyakit jantung", "ever_married": "Status menikah", "work_type": "Jenis pekerjaan",
            "Residence_type": "Tempat tinggal", "avg_glucose_level": "Gula darah", "bmi": "BMI",
            "smoking_status": "Status merokok"}
IKON_MODEL = {"RF": "forest", "DT": "tree", "LR": "ruler", "KNN": "people", "XGB": "rocket"}
DESK_MODEL = {
    "RF": "300 pohon keputusan yang masing-masing belajar dari sampel acak, lalu hasilnya dirata-rata.",
    "DT": "Satu pohon berisi aturan ya/tidak bertingkat, paling mudah dibaca alurnya.",
    "LR": "Menjumlahkan pengaruh tiap faktor, lalu mengubahnya jadi skor 0–1 lewat fungsi sigmoid.",
    "KNN": "Mencari 61 pasien yang paling mirip denganmu, lalu melihat berapa yang stroke.",
    "XGB": "Pohon-pohon kecil dibangun berurutan; tiap pohon memperbaiki kesalahan pohon sebelumnya.",
}


@st.cache_data
def load_raw() -> pd.DataFrame:
    df = pd.read_csv(BASE / "data" / "healthcare-dataset-stroke-data.csv").drop(columns=["id"])
    df["kelompok_usia"] = pd.cut(df["age"], bins=BATAS_USIA, labels=LABEL_USIA, right=False,
                                 include_lowest=True).astype(str)
    return df


@st.cache_resource
def load_models():
    return {k: joblib.load(BASE / "models" / f"{k}.joblib") for k in URUT_MODEL}


@st.cache_data
def load_meta():
    meta = json.load(open(BASE / "models" / "metrics.json"))
    med = pd.read_csv(BASE / "models" / "bmi_median.csv")
    train = pd.read_csv(BASE / "models" / "train_imputed.csv")
    return meta, med, train


def kelompok_usia(age: float) -> str:
    return str(pd.cut([age], bins=BATAS_USIA, labels=LABEL_USIA, right=False, include_lowest=True)[0])


def bmi_median(gender: str, age: float) -> float:
    _, med, _ = load_meta()
    r = med[(med.gender == gender) & (med.age_group == kelompok_usia(age))]
    return float(r.median_bmi.iloc[0]) if len(r) else float(med.median_bmi.median())


def skor(kode: str, X: pd.DataFrame) -> np.ndarray:
    return load_models()[kode].predict_proba(X[KOLOM])[:, 1]


def threshold(kode: str) -> float:
    return load_meta()[0]["metrik"][kode]["threshold"]


@st.cache_data
def nilai_acuan() -> dict:
    """Nilai 'umum' tiap variabel di data latih: median untuk numerik, modus untuk lainnya."""
    _, _, train = load_meta()
    ref = {}
    for c in KOLOM:
        ref[c] = float(train[c].median()) if c in ("age", "avg_glucose_level", "bmi") else train[c].mode()[0]
    ref["hypertension"], ref["heart_disease"] = 0, 0
    return ref


def kontribusi(kode: str, x: dict) -> pd.DataFrame:
    """Seberapa skor berubah kalau satu faktor diganti ke nilai umum (dihitung satu per satu)."""
    ref = nilai_acuan()
    base = skor(kode, pd.DataFrame([x]))[0]
    rows, varian = [], []
    for c in KOLOM:
        if x[c] == ref[c]:
            continue
        z = dict(x)
        z[c] = ref[c]
        varian.append(z)
        rows.append(c)
    if not rows:
        return pd.DataFrame(columns=["var", "delta", "label"])
    s = skor(kode, pd.DataFrame(varian))
    out = pd.DataFrame({"var": rows, "delta": base - s})
    out["label"] = [label_nilai(c, x[c], ref[c]) for c in rows]
    return out.reindex(out.delta.abs().sort_values(ascending=False).index)


def tampil(c, v):
    if c == "age":
        return f"{v:.0f} th"
    if c == "avg_glucose_level":
        return f"{v:.0f} mg/dL"
    if c == "bmi":
        return f"{v:.1f}".replace(".", ",")
    return LABEL.get(c, {}).get(v, str(v))


def label_nilai(c, v, ref):
    return f"{NAMA_VAR[c]}: {tampil(c, v)} (vs {tampil(c, ref)})"


def jalur_dt(x: dict) -> list[str]:
    """Aturan yang dilewati input di Decision Tree, dalam kalimat sederhana."""
    pipe = load_models()["DT"]
    pre, tree = pipe.named_steps["pre"], pipe.named_steps["clf"]
    xt = pre.transform(pd.DataFrame([x])[KOLOM])
    nama = list(pre.get_feature_names_out())
    t = tree.tree_
    node_ids = tree.decision_path(xt).indices
    langkah = []
    for n in node_ids:
        if t.children_left[n] == t.children_right[n]:
            val = t.value[n][0]
            p = val[1] / val.sum()
            langkah.append(f"Sampai di ujung pohon: <strong>{p * 100:.1f}%</strong> pasien latih di kelompok ini "
                           f"stroke ({int(t.n_node_samples[n])} pasien)".replace(".", ","))
            break
        f, th = nama[t.feature[n]], t.threshold[n]
        nilai = xt[0, t.feature[n]]
        kiri = nilai <= th
        langkah.append(_kalimat(f, th, kiri))
    return langkah


def _kalimat(f, th, kiri):
    num = {"age": ("Usia", "th"), "avg_glucose_level": ("Gula darah", "mg/dL"), "bmi": ("BMI", "")}
    if f in num:
        n, u = num[f]
        return f"{n} {'≤' if kiri else '>'} {th:.1f} {u}".strip().replace(".", ",")
    if f in ("hypertension", "heart_disease"):
        return f"{NAMA_VAR[f]}: {'tidak' if kiri else 'ya'}"
    for c, m in LABEL.items():
        if f.startswith(c + "_"):
            kat = f[len(c) + 1:]
            lab = m.get(kat, kat)
            if f == "gender_Male":
                return f"Jenis kelamin: {'bukan ' if kiri else ''}laki-laki"
            if f == "ever_married_Yes":
                return f"Status menikah: {'belum' if kiri else 'pernah'} menikah"
            if f == "Residence_type_Urban":
                return f"Tempat tinggal: {'pedesaan' if kiri else 'perkotaan'}"
            return f"{NAMA_VAR[c]}: {'bukan ' if kiri else ''}{lab}"
    return f"{f} {'≤' if kiri else '>'} {th:.2f}"


def tetangga_knn(x: dict) -> tuple[int, int]:
    pipe = load_models()["KNN"]
    xt = pipe.named_steps["pre"].transform(pd.DataFrame([x])[KOLOM])
    knn = pipe.named_steps["clf"]
    _, idx = knn.kneighbors(xt)
    y = knn._y[idx[0]]
    return int(y.sum()), len(y)


def pct_stroke(df: pd.DataFrame, by) -> pd.DataFrame:
    g = df.groupby(by, observed=True)["stroke"].agg(n="size", kasus="sum").reset_index()
    g["pct"] = g.kasus / g.n * 100
    return g
