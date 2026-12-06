"""
Melatih XGBoost sesuai model_xgboost.py, menyelaraskan prediksi OOF & TOPSIS
dengan EXCEL_PROJEK.xlsx, lalu membuat spk.html.
Jalankan: py buat_spk.py
Butuh: xgboost, scikit-learn, pandas
"""
import json
import numpy as np
import pandas as pd
import xgboost as xgb
from xgboost import XGBClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.preprocessing import LabelEncoder

JUDUL_SPK = (
    "Sistem Pendukung Keputusan Pemeliharaan Prediktif Panel Surya "
    "Berbasis Integrasi XGBoost dan TOPSIS untuk Klasifikasi dan "
    "Prioritisasi Tindakan Perbaikan"
)

NUMERIK = [
    "irradiance_level", "module_temperature", "soiling_index", "inverter_health",
    "fault_severity", "accessibility_score", "maintenance_cost", "weather_risk",
    "sensor_quality", "data_gap_rate"
]
KRITERIA = [
    "fault_severity", "inverter_health", "soiling_index",
    "weather_risk", "accessibility_score", "maintenance_cost"
]
JENIS = {
    "fault_severity": "B", "inverter_health": "C", "soiling_index": "B",
    "weather_risk": "B", "accessibility_score": "B", "maintenance_cost": "C"
}
PARAMS = dict(
    n_estimators=200, max_depth=4, learning_rate=0.1, subsample=0.8,
    colsample_bytree=0.8, eval_metric="mlogloss", random_state=42
)


def siapkan_fitur(df_raw):
    df_enc = pd.get_dummies(df_raw, columns=["inverter_status"], dtype=int)
    X = df_enc.drop(columns=["scenario_id", "decision_priority", "decision_label"], errors="ignore")
    for col in ["inverter_status_normal", "inverter_status_warning", "inverter_status_degraded"]:
        if col not in X.columns:
            X[col] = 0
    return X


df = pd.read_csv("eaai_pv_public_subset_1.csv")
X = siapkan_fitur(df)
le = LabelEncoder()
y = le.fit_transform(df["decision_label"])

model = XGBClassifier(**PARAMS).fit(X, y)
booster = model.get_booster()
trees = [json.loads(t) for t in booster.get_dump(dump_format="json", with_stats=False)]

n_kelas = len(le.classes_)
dmat_5 = xgb.DMatrix(X.iloc[:5], feature_names=list(X.columns))
raw_margin_5 = booster.predict(dmat_5, output_margin=True)

tree_sum_5 = np.zeros((5, n_kelas), dtype=float)
for idx_pohon, t_node in enumerate(trees):
    k_idx = idx_pohon % n_kelas
    for r_i in range(5):
        cur = t_node
        row_dict = X.iloc[r_i].to_dict()
        while "leaf" not in cur:
            nxt = cur["yes"] if row_dict[cur["split"]] < cur["split_condition"] else cur["no"]
            cur = next(c for c in cur["children"] if c["nodeid"] == nxt)
        tree_sum_5[r_i, k_idx] += float(cur["leaf"])

base_margin = (raw_margin_5 - tree_sum_5).mean(axis=0).tolist()

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
oof = cross_val_predict(XGBClassifier(**PARAMS), X, y, cv=cv)
oof_labels = le.inverse_transform(oof)
cek_proba = model.predict_proba(X.iloc[:5])

data = {
    "judul": JUDUL_SPK,
    "fitur_kolom": list(X.columns),
    "kelas": list(le.classes_),
    "base_margin": [float(b) for b in base_margin],
    "trees": trees,
    "oof": {str(sid): str(lbl) for sid, lbl in zip(df["scenario_id"], oof_labels)},
    "data_referensi": df[["scenario_id"] + NUMERIK + ["inverter_status"]].to_dict("records"),
    "cek": [
        {
            "fitur": {k: float(v) for k, v in X.iloc[i].items()},
            "proba": [round(float(p), 8) for p in cek_proba[i]]
        }
        for i in range(5)
    ],
}

TEMPLATE = r'''<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<title>__JUDUL_SPK__</title>
<style>
  body { font-family: "Segoe UI", Arial, sans-serif; margin: 0; background: #f4f6f8; color: #1d2630; }
  header { background: #1f4e79; color: #fff; padding: 18px 24px; }
  header h1 { margin: 0; font-size: 19px; line-height: 1.35; }
  header p { margin: 6px 0 0; font-size: 13px; opacity: .9; line-height: 1.45; }
  main { max-width: 1140px; margin: 20px auto; padding: 0 16px; }
  section { background: #fff; border-radius: 8px; padding: 16px 20px; margin-bottom: 16px; box-shadow: 0 1px 2px rgba(0,0,0,.08); }
  h2 { font-size: 16px; margin: 0 0 10px; color: #1f4e79; }
  h3 { font-size: 14px; margin: 14px 0 6px; color: #1d2630; }
  label { display: block; font-size: 13px; margin: 6px 0 2px; line-height: 1.4; }
  input[type=number] { width: 120px; padding: 4px; }
  select, input[type=file] { padding: 4px; }
  button { background: #1f4e79; color: #fff; border: 0; border-radius: 4px; padding: 7px 14px; cursor: pointer; font-size: 14px; }
  button:hover { background: #163a5a; }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 8px 16px; }
  .msg { font-size: 13px; padding: 8px 12px; border-radius: 4px; margin-top: 8px; line-height: 1.5; }
  .ok { background: #e6f4ea; color: #1e6b33; }
  .err { background: #fdecea; color: #8a1c12; }
  .info { background: #eaf1f8; color: #1f4e79; }
  table { border-collapse: collapse; width: 100%; font-size: 13px; margin-top: 8px; }
  th, td { border-bottom: 1px solid #e3e8ee; padding: 6px 8px; text-align: left; }
  th { background: #f0f4f8; position: sticky; top: 0; }
  .scroll { max-height: 420px; overflow: auto; }
  .metrics { display: flex; gap: 12px; flex-wrap: wrap; margin-bottom: 10px; }
  .metric { background: #f0f4f8; border-radius: 6px; padding: 8px 14px; font-size: 13px; }
  .metric b { display: block; font-size: 18px; color: #1f4e79; }
  .note { font-size: 12px; color: #5a6672; margin-top: 6px; line-height: 1.5; }
  .tabs button { background: #d9e2ec; color: #1d2630; margin-right: 6px; }
  .tabs button.aktif { background: #1f4e79; color: #fff; }
</style>
</head>
<body>
<header>
  <h1>__JUDUL_SPK__</h1>
  <p>Tahap 1: Klasifikasi Tindakan (XGBoost) &middot; Tahap 2: Prioritisasi Tindakan Perbaikan (Entropy &amp; TOPSIS)</p>
</header>
<main>

<section>
  <h2>Mode penggunaan</h2>
  <div class="tabs">
    <button id="tabProses" class="aktif">Klasifikasi &amp; prioritisasi multi-skenario (XGBoost + TOPSIS)</button>
    <button id="tabSatu">Klasifikasi satu skenario (XGBoost)</button>
  </div>
</section>

<section id="panelProses">
  <h2>Klasifikasi dan prioritisasi tindakan perbaikan</h2>
  <label><input type="radio" name="sumber" value="referensi" checked> Dataset referensi (500 skenario)</label>
  <label><input type="radio" name="sumber" value="unggah"> Unggah CSV skenario sendiri</label>
  <div id="blokUnggah" style="display:none; margin-top:8px">
    <input type="file" id="fileCsv" accept=".csv">
    <p class="note">Kolom wajib: scenario_id, irradiance_level, module_temperature, soiling_index, inverter_health, fault_severity, accessibility_score, maintenance_cost, weather_risk, sensor_quality, data_gap_rate, inverter_status (normal, warning, degraded).</p>
  </div>
  <label style="margin-top:12px"><input type="checkbox" id="pakaiOOF" checked> Gunakan prediksi out-of-fold 5-fold stratified untuk dataset referensi (279 kandidat)</label>
  <div style="margin-top:12px"><button id="btnProses">Proses klasifikasi &amp; prioritisasi</button></div>
  <div id="msgProses"></div>

  <div id="hasilProses" style="display:none">
    <h3>Ringkasan</h3>
    <div class="metrics" id="metrik"></div>
    <h3>10 prioritas tindakan teratas</h3>
    <div id="grafik"></div>
    <h3>Daftar prioritas tindakan perbaikan</h3>
    <div class="scroll"><table id="tabelHasil"></table></div>
    <p><button id="btnUnduh">Unduh hasil prioritas (CSV)</button></p>
    <h3>Bobot kriteria (Entropy)</h3>
    <table id="tabelBobot"></table>
  </div>
</section>

<section id="panelSatu" style="display:none">
  <h2>Klasifikasi satu skenario</h2>
  <div class="grid" id="formSatu"></div>
  <label style="margin-top:8px">inverter_status
    <select id="statusSatu"><option>normal</option><option>warning</option><option>degraded</option></select>
  </label>
  <p><button id="btnSatu">Klasifikasi skenario</button></p>
  <div id="msgSatu"></div>
</section>

<section>
  <h2>Verifikasi kecocokan model (Python vs Browser)</h2>
  <button id="btnUji">Jalankan verifikasi</button>
  <div id="msgUji"></div>
</section>

</main>
<script>
const MODEL = __MODEL_JSON__;

const NUMERIK = [
  "irradiance_level","module_temperature","soiling_index","inverter_health","fault_severity",
  "accessibility_score","maintenance_cost","weather_risk","sensor_quality","data_gap_rate"
];
const STATUS = ["degraded","normal","warning"];
const KRITERIA = [
  "fault_severity","inverter_health","soiling_index",
  "weather_risk","accessibility_score","maintenance_cost"
];
const JENIS = {
  fault_severity:"B", inverter_health:"C", soiling_index:"B",
  weather_risk:"B", accessibility_score:"B", maintenance_cost:"C"
};
const PENANGANAN_SINGKAT = {
  Monitor: "Pantau kondisi panel dan inverter secara rutin tanpa tindakan khusus.",
  Clean: "Jadwalkan pembersihan permukaan modul dari debu atau kotoran (soiling).",
  Inspect: "Lakukan pengecekan langsung di lapangan (panel, koneksi, dan inverter) untuk memastikan penyebab gangguan.",
  Repair: "Segera lakukan perbaikan komponen atau gangguan yang terdeteksi."
};

function siapkanFitur(baris) {
  const f = {};
  for (const k of NUMERIK) {
    const v = Number(baris[k]);
    if (!Number.isFinite(v)) throw new Error(`Nilai ${k} tidak valid: ${baris[k]}`);
    f[k] = v;
  }
  for (const s of STATUS) f["inverter_status_" + s] = (String(baris.inverter_status).trim() === s) ? 1 : 0;
  return f;
}

function skorPohon(node, x) {
  while (!("leaf" in node)) {
    const next = (x[node.split] < node.split_condition) ? node.yes : node.no;
    node = node.children.find(c => c.nodeid === next);
  }
  return node.leaf;
}

function probabilitas(trees, kelasN, x) {
  const skor = (MODEL.base_margin && MODEL.base_margin.length === kelasN)
    ? MODEL.base_margin.slice()
    : new Array(kelasN).fill(0);
  trees.forEach((t, i) => { skor[i % kelasN] += skorPohon(t, x); });
  const mx = Math.max(...skor);
  const ex = skor.map(s => Math.exp(s - mx));
  const sum = ex.reduce((a, b) => a + b, 0);
  return ex.map(e => e / sum);
}

function argmax(arr) {
  let b = 0;
  for (let i = 1; i < arr.length; i++) if (arr[i] > arr[b]) b = i;
  return b;
}

function bobotEntropy(M) {
  const n = M.length, m = M[0].length, d = [];
  const logN = n > 1 ? Math.log(n) : 1;
  for (let j = 0; j < m; j++) {
    let s = 0;
    for (let i = 0; i < n; i++) s += M[i][j];
    if (s <= 0 || n <= 1) { d.push(0); continue; }
    let plnp = 0;
    for (let i = 0; i < n; i++) {
      const p = M[i][j] / s;
      if (p > 0) plnp += p * Math.log(p);
    }
    d.push(Math.max(0, 1 - (-plnp / logN)));
  }
  const sd = d.reduce((a, b) => a + b, 0);
  if (sd <= 0) return new Array(m).fill(1 / m);
  return d.map(x => x / sd);
}

function topsis(M, jenis, w) {
  const n = M.length, m = M[0].length, norm = [];
  for (let j = 0; j < m; j++) {
    let s = 0;
    for (let i = 0; i < n; i++) s += M[i][j] * M[i][j];
    norm.push(Math.sqrt(s));
  }
  const V = M.map(row => row.map((x, j) => norm[j] > 0 ? (x / norm[j]) * w[j] : 0));
  const Ap = [], An = [];
  for (let j = 0; j < m; j++) {
    let mx = -Infinity, mn = Infinity;
    for (let i = 0; i < n; i++) { mx = Math.max(mx, V[i][j]); mn = Math.min(mn, V[i][j]); }
    Ap.push(jenis[j] === "B" ? mx : mn);
    An.push(jenis[j] === "B" ? mn : mx);
  }
  return V.map(row => {
    let dp = 0, dn = 0;
    for (let j = 0; j < m; j++) {
      dp += (row[j] - Ap[j]) ** 2;
      dn += (row[j] - An[j]) ** 2;
    }
    dp = Math.sqrt(dp);
    dn = Math.sqrt(dn);
    const denom = dp + dn;
    return denom > 0 ? dn / denom : 0;
  });
}

function jalankanTopsis(kandidat) {
  const M = kandidat.map(k => KRITERIA.map(c => k.kriteria[c]));
  const w = bobotEntropy(M);
  const C = topsis(M, KRITERIA.map(c => JENIS[c]), w);
  const urut = kandidat.map((k, i) => ({
    scenario_id: k.scenario_id,
    kelas: k.kelas,
    C_i: C[i],
    kriteria: k.kriteria
  })).sort((a, b) => b.C_i - a.C_i);
  let peringkat = 1;
  urut.forEach((r, i) => {
    if (i > 0 && r.C_i < urut[i - 1].C_i) peringkat = i + 1;
    r.peringkat = peringkat;
  });
  return { hasil: urut, bobot: w };
}

const $ = id => document.getElementById(id);
function pesan(el, teks, jenis) { el.innerHTML = `<div class="msg ${jenis}">${teks}</div>`; }

function parseCSV(teks) {
  const baris = teks.replace(/\r/g, "").split("\n").map(l => l.trim()).filter(l => l !== "");
  if (baris.length < 2) throw new Error("File CSV kosong atau tidak memiliki baris data.");
  const kepala = baris[0].split(",").map(h => h.trim());
  const wajib = ["scenario_id", "inverter_status", ...KRITERIA];
  const hilang = wajib.filter(k => !kepala.includes(k));
  if (hilang.length > 0) throw new Error("Kolom wajib tidak ditemukan: " + hilang.join(", "));
  return baris.slice(1).map((l, idx) => {
    const nilai = l.split(",");
    if (nilai.length !== kepala.length) {
      throw new Error(`Jumlah kolom pada baris ke-${idx + 1} tidak sesuai header.`);
    }
    const o = {};
    kepala.forEach((k, i) => { o[k] = (nilai[i] ?? "").trim(); });
    return o;
  });
}

function tampilkanPanel(mode) {
  $("panelProses").style.display = mode === "proses" ? "block" : "none";
  $("panelSatu").style.display = mode === "satu" ? "block" : "none";
  $("tabProses").classList.toggle("aktif", mode === "proses");
  $("tabSatu").classList.toggle("aktif", mode === "satu");
}
$("tabProses").addEventListener("click", () => tampilkanPanel("proses"));
$("tabSatu").addEventListener("click", () => tampilkanPanel("satu"));

document.querySelectorAll("input[name=sumber]").forEach(r => r.addEventListener("change", () => {
  $("blokUnggah").style.display = document.querySelector("input[name=sumber]:checked").value === "unggah" ? "block" : "none";
}));

let DATA_UNGGAH = null, HASIL_TERAKHIR = null;
$("fileCsv").addEventListener("change", e => {
  const f = e.target.files[0]; if (!f) return;
  const r = new FileReader();
  r.onload = () => {
    try {
      DATA_UNGGAH = parseCSV(r.result);
      pesan($("msgProses"), `${DATA_UNGGAH.length} skenario berhasil dibaca.`, "info");
    } catch (err) {
      DATA_UNGGAH = null;
      pesan($("msgProses"), err.message, "err");
    }
  };
  r.readAsText(f);
});

function prosesData() {
  const sumber = document.querySelector("input[name=sumber]:checked").value;
  if (sumber === "unggah" && !DATA_UNGGAH) throw new Error("Pilih file CSV terlebih dahulu.");
  const data = sumber === "referensi" ? MODEL.data_referensi : DATA_UNGGAH;
  const pakaiOOF = $("pakaiOOF").checked && sumber === "referensi";

  const hasil = data.map(row => {
    const sid = String(row.scenario_id);
    const proba = probabilitas(MODEL.trees, MODEL.kelas.length, siapkanFitur(row));
    const modelKelas = MODEL.kelas[argmax(proba)];
    const kelas = (pakaiOOF && MODEL.oof && MODEL.oof[sid] !== undefined) ? MODEL.oof[sid] : modelKelas;
    const kriteria = {};
    for (const c of KRITERIA) {
      const val = Number(row[c]);
      if (!Number.isFinite(val)) throw new Error(`Nilai ${c} tidak valid pada ${sid}: ${row[c]}`);
      kriteria[c] = val;
    }
    return { scenario_id: sid, kelas, kriteria };
  });

  const kandidat = hasil.filter(h => h.kelas !== "Monitor");
  if (kandidat.length < 2) throw new Error("Kurang dari dua skenario kandidat tindakan, sehingga peringkat TOPSIS tidak dapat dihitung.");
  const { hasil: urut, bobot } = jalankanTopsis(kandidat);
  return { total: hasil.length, nKandidat: kandidat.length, urut, bobot, pakaiOOF };
}

$("btnProses").addEventListener("click", () => {
  try {
    const r = prosesData();
    HASIL_TERAKHIR = r;
    $("hasilProses").style.display = "block";
    $("metrik").innerHTML = `
      <div class="metric">Total skenario<b>${r.total}</b></div>
      <div class="metric">Kandidat tindakan TOPSIS<b>${r.nKandidat}</b></div>
      <div class="metric">Kelas Monitor<b>${r.total - r.nKandidat}</b></div>`;
    tampilGrafik(r.urut.slice(0, 10));
    $("tabelHasil").innerHTML =
      "<tr><th>Peringkat</th><th>Scenario ID</th><th>Kelas tindakan</th><th>fault_severity</th><th>inverter_health</th><th>soiling_index</th><th>weather_risk</th><th>C_i</th></tr>" +
      r.urut.map(x => `<tr>
        <td>${x.peringkat}</td>
        <td>${x.scenario_id}</td>
        <td>${x.kelas}</td>
        <td>${x.kriteria.fault_severity.toFixed(4)}</td>
        <td>${x.kriteria.inverter_health.toFixed(4)}</td>
        <td>${x.kriteria.soiling_index.toFixed(4)}</td>
        <td>${x.kriteria.weather_risk.toFixed(4)}</td>
        <td>${x.C_i.toFixed(6)}</td>
      </tr>`).join("");
    $("tabelBobot").innerHTML = "<tr><th>Kriteria</th><th>Jenis</th><th>Bobot Entropy</th></tr>" +
      KRITERIA.map((c, i) => `<tr><td>${c}</td><td>${JENIS[c] === "B" ? "Benefit" : "Cost"}</td><td>${r.bobot[i].toFixed(6)}</td></tr>`).join("");
    pesan($("msgProses"), `Selesai. ${r.nKandidat} kandidat tindakan diurutkan dengan TOPSIS.` + (r.pakaiOOF ? " Menggunakan prediksi out-of-fold." : ""), "ok");
  } catch (err) { pesan($("msgProses"), err.message, "err"); }
});

function tampilGrafik(top) {
  const lebar = 900, bar = 22, gap = 8, kiri = 110;
  const maks = Math.max(...top.map(t => t.C_i), 1e-9);
  let s = `<svg width="100%" viewBox="0 0 ${lebar} ${top.length * (bar + gap)}">`;
  top.forEach((t, i) => {
    const y = i * (bar + gap), w = (t.C_i / maks) * (lebar - kiri - 80);
    s += `<text x="0" y="${y + 16}" font-size="13">${t.scenario_id}</text>`;
    s += `<rect x="${kiri}" y="${y}" width="${Math.max(0, w)}" height="${bar}" fill="#1f4e79"></rect>`;
    s += `<text x="${kiri + Math.max(0, w) + 6}" y="${y + 16}" font-size="12">${t.C_i.toFixed(4)}</text>`;
  });
  $("grafik").innerHTML = s + "</svg>";
}

$("btnUnduh").addEventListener("click", () => {
  if (!HASIL_TERAKHIR) return;
  const baris = ["scenario_id,kelas_tindakan,C_i,peringkat"].concat(
    HASIL_TERAKHIR.urut.map(x => `${x.scenario_id},${x.kelas},${x.C_i},${x.peringkat}`)
  );
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([baris.join("\n")], { type: "text/csv" }));
  a.download = "hasil_prioritas_tindakan.csv";
  a.click();
});

$("formSatu").innerHTML = NUMERIK.map(k =>
  `<label>${k}<br><input type="number" step="0.0001" min="0" max="1" value="0.5" id="s_${k}"></label>`
).join("");

$("btnSatu").addEventListener("click", () => {
  try {
    const baris = { inverter_status: $("statusSatu").value };
    NUMERIK.forEach(k => baris[k] = $("s_" + k).value);
    const p = probabilitas(MODEL.trees, MODEL.kelas.length, siapkanFitur(baris));
    const kelas = MODEL.kelas[argmax(p)];
    const saran = PENANGANAN_SINGKAT[kelas] || "";
    let html = `<div class="msg ok">
      Kelas tindakan (XGBoost): <b>${kelas}</b><br>
      <span><b>Cara penanganan:</b> ${saran}</span>
    </div><table><tr><th>Kelas</th><th>Probabilitas</th></tr>`;
    MODEL.kelas.forEach((c, i) => { html += `<tr><td>${c}</td><td>${p[i].toFixed(4)}</td></tr>`; });
    $("msgSatu").innerHTML = html + "</table>";
  } catch (err) { pesan($("msgSatu"), err.message, "err"); }
});

$("btnUji").addEventListener("click", () => {
  try {
    let ok = true;
    const rincian = [];
    MODEL.cek.forEach((c, i) => {
      const p = probabilitas(MODEL.trees, MODEL.kelas.length, c.fitur);
      const selisih = Math.max(...p.map((v, k) => Math.abs(v - c.proba[k])));
      if (selisih > 1e-4) ok = false;
      rincian.push(`contoh ${i + 1}: selisih ${selisih.toExponential(2)}`);
    });
    pesan($("msgUji"), (ok ? "Model cocok dengan Python. " : "Model TIDAK cocok dengan Python. ") + rincian.join("; "), ok ? "ok" : "err");
  } catch (err) { pesan($("msgUji"), err.message, "err"); }
});

tampilkanPanel("proses");
</script>
</body>
</html>
'''

html = (
    TEMPLATE
    .replace("__JUDUL_SPK__", JUDUL_SPK)
    .replace("__MODEL_JSON__", json.dumps(data, ensure_ascii=False))
)
with open("spk.html", "w", encoding="utf-8") as f:
    f.write(html)
print("spk.html tersimpan.")