"""
Melatih XGBoost sekali dan menyimpan model ke model_spk.json.
Membutuhkan: xgboost, scikit-learn, pandas
"""
import json
import pandas as pd
from xgboost import XGBClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.preprocessing import LabelEncoder

NUMERIK = ["irradiance_level", "module_temperature", "soiling_index", "inverter_health",
           "fault_severity", "accessibility_score", "maintenance_cost", "weather_risk",
           "sensor_quality", "data_gap_rate"]
STATUS = ["degraded", "normal", "warning"]
PARAMS = dict(n_estimators=200, max_depth=4, learning_rate=0.1, subsample=0.8,
              colsample_bytree=0.8, eval_metric="mlogloss", random_state=42)


def siapkan(df):
    X = df[NUMERIK].astype(float).copy()
    for s in STATUS:
        X[f"inverter_status_{s}"] = (df["inverter_status"] == s).astype(int)
    return X


df = pd.read_csv("eaai_pv_public_subset_1.csv")
X = siapkan(df)
le = LabelEncoder()
y = le.fit_transform(df["decision_label"])

# Model utama untuk skenario baru
model = XGBClassifier(**PARAMS).fit(X, y)
trees = [json.loads(t) for t in model.get_booster().get_dump(dump_format="json", with_stats=False)]

# Prediksi out-of-fold untuk mereproduksi hasil penelitian (279 kandidat)
oof = cross_val_predict(XGBClassifier(**PARAMS), X, y,
                        cv=StratifiedKFold(n_splits=5, shuffle=True, random_state=42))

# Contoh untuk uji kecocokan di browser
cek_proba = model.predict_proba(X.iloc[:5])
cek = [{"fitur": {k: float(v) for k, v in X.iloc[i].items()},
        "proba": [round(float(p), 8) for p in cek_proba[i]]} for i in range(5)]

out = {
    "kelas": list(le.classes_),
    "trees": trees,
    "oof": {sid: str(lbl) for sid, lbl in zip(df["scenario_id"], le.inverse_transform(oof))},
    "data_referensi": df[["scenario_id"] + NUMERIK + ["inverter_status"]].to_dict("records"),
    "cek": cek,
}
with open("model_spk.json", "w", encoding="utf-8") as f:
    json.dump(out, f)
print("model_spk.json tersimpan. Jumlah pohon:", len(trees))