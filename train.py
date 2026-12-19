"""Latih 5 model akhir (sama dengan notebook FP DMV) lalu simpan ke folder models/.

Jalankan sekali dari folder proyek:  python train.py
"""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from imblearn.over_sampling import SMOTE, BorderlineSMOTE
from imblearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, confusion_matrix, fbeta_score,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier

BASE = Path(__file__).parent
OUT = BASE / "models"
OUT.mkdir(exist_ok=True)

NUM = ["age", "avg_glucose_level", "bmi"]
KAT = ["gender", "ever_married", "work_type", "Residence_type", "smoking_status"]
BIN = ["hypertension", "heart_disease"]
BATAS_USIA = [0, 2, 5, 12, 18, 30, 45, 60, float("inf")]
LABEL_USIA = ["0 - <2", "2 - <5", "5 - <12", "12 - <18", "18 - <30", "30 - <45", "45 - <60", "60+"]

# ---------------------------------------------------------------- data & split
df = pd.read_csv(BASE / "data" / "healthcare-dataset-stroke-data.csv")
X = df.drop(columns=["id", "stroke"])
y = df["stroke"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
X_train, X_test = X_train.copy(), X_test.copy()

# imputasi BMI: median per jenis kelamin x kelompok usia, dari data train saja
for d in (X_train, X_test):
    d["kelompok_usia"] = pd.cut(d["age"], bins=BATAS_USIA, labels=LABEL_USIA, right=False, include_lowest=True)
median_bmi = X_train.groupby(["gender", "kelompok_usia"], observed=True)["bmi"].median()
for d in (X_train, X_test):
    kunci = list(zip(d["gender"], d["kelompok_usia"]))
    d["bmi"] = d["bmi"].fillna(pd.Series(kunci, index=d.index).map(median_bmi))
X_train, X_test = X_train.drop(columns="kelompok_usia"), X_test.drop(columns="kelompok_usia")
median_bmi.reset_index().rename(columns={"kelompok_usia": "age_group", "bmi": "median_bmi"}) \
    .assign(age_group=lambda d: d.age_group.astype(str)).to_csv(OUT / "bmi_median.csv", index=False)

# ---------------------------------------------------------------- preprocessing
pre_scaled = ColumnTransformer([
    ("num", StandardScaler(), NUM),
    ("cat", OneHotEncoder(drop="if_binary", handle_unknown="ignore", sparse_output=False), KAT),
    ("bin", "passthrough", BIN)], verbose_feature_names_out=False)
pre_unscaled = ColumnTransformer([
    ("cat", OneHotEncoder(drop="if_binary", handle_unknown="ignore", sparse_output=False), KAT),
    ("bin", "passthrough", BIN),
    ("num", "passthrough", NUM)], verbose_feature_names_out=False)
spw = (y_train == 0).sum() / (y_train == 1).sum()

# ---------------------------------------------------------------- konfigurasi akhir (hasil tuning notebook)
MODEL = {
    "LR": dict(nama="Regresi Logistik", handling="SMOTE", threshold=0.565335,
               pipe=Pipeline([("pre", pre_scaled), ("rs", SMOTE(random_state=42)),
                              ("clf", LogisticRegression(solver="liblinear", penalty="l1", C=0.1,
                                                         max_iter=3000, random_state=42))])),
    "DT": dict(nama="Decision Tree", handling="Tanpa penanganan (baseline)", threshold=0.051423,
               pipe=Pipeline([("pre", pre_unscaled),
                              ("clf", DecisionTreeClassifier(max_depth=5, min_samples_leaf=10, random_state=42))])),
    "KNN": dict(nama="K-Nearest Neighbors", handling="Borderline-SMOTE", threshold=0.525253,
                pipe=Pipeline([("pre", pre_scaled), ("rs", BorderlineSMOTE(random_state=42)),
                               ("clf", KNeighborsClassifier(n_neighbors=61, weights="distance"))])),
    "RF": dict(nama="Random Forest", handling="Class weight (balanced_subsample)", threshold=0.524838,
               pipe=Pipeline([("pre", pre_unscaled),
                              ("clf", RandomForestClassifier(n_estimators=300, max_depth=8, min_samples_leaf=20,
                                                             max_features="sqrt", class_weight="balanced_subsample",
                                                             random_state=42, n_jobs=-1))])),
    "XGB": dict(nama="XGBoost", handling=f"scale_pos_weight ({spw:.2f})".replace(".", ","), threshold=0.266856,
                pipe=Pipeline([("pre", pre_unscaled),
                               ("clf", XGBClassifier(n_estimators=200, learning_rate=0.05, max_depth=4, subsample=0.6,
                                                     colsample_bytree=0.6, min_child_weight=5, scale_pos_weight=spw,
                                                     eval_metric="logloss", random_state=42))])),
}

metrik = {}
for kode, m in MODEL.items():
    m["pipe"].fit(X_train, y_train)
    p = m["pipe"].predict_proba(X_test)[:, 1]
    pred = (p >= m["threshold"]).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_test, pred).ravel()
    metrik[kode] = dict(nama=m["nama"], handling=m["handling"], threshold=m["threshold"],
                        recall=recall_score(y_test, pred), precision=precision_score(y_test, pred),
                        f2=fbeta_score(y_test, pred, beta=2), pr_auc=average_precision_score(y_test, p),
                        roc_auc=roc_auc_score(y_test, p), tp=int(tp), fn=int(fn), fp=int(fp), tn=int(tn))
    joblib.dump(m["pipe"], OUT / f"{kode}.joblib", compress=3)
    r = metrik[kode]
    print(f"{kode:4s} thr={r['threshold']:.3f} recall={r['recall']:.3f} prec={r['precision']:.3f} "
          f"F2={r['f2']:.3f} PR-AUC={r['pr_auc']:.3f}  TP/FN/FP/TN={tp}/{fn}/{fp}/{tn}")

# data latih (sesudah imputasi) dipakai untuk penjelasan KNN dan rata-rata LR
X_train.assign(stroke=y_train.values).to_csv(OUT / "train_imputed.csv", index=False)
json.dump(dict(metrik=metrik, n_train=len(X_train), n_test=len(X_test), spw=float(spw)),
          open(OUT / "metrics.json", "w"), indent=2)
print("selesai ->", OUT)
