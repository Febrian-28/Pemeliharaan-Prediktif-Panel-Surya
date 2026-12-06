# SolarGuard 4D — Sistem Pendukung Keputusan Pemeliharaan Prediktif Panel Surya

**SolarGuard 4D** adalah aplikasi web berbasis *client-side* untuk membantu pemeliharaan prediktif (*predictive maintenance*) panel surya. Aplikasi ini menggabungkan **XGBoost** untuk mengklasifikasikan jenis tindakan yang dibutuhkan, serta **Entropy–TOPSIS** untuk menyusun urutan prioritas perbaikan secara otomatis.

Selain analisis data, aplikasi ini juga menyediakan tampilan **4D interaktif menggunakan Three.js** (visualisasi 3D ditambah simulasi waktu matahari, bayangan, efek panas/asap, dan aliran energi), lengkap dengan fitur simulasi satu skenario dan pembuat berkas CSV.

---

## Fitur Utama

* **Dashboard 4D Array Panel Surya (Three.js)**
* Menampilkan 24 panel dengan prioritas tertinggi lengkap dengan label peringkat (`#1`–`#24`) dan warna indikator status.
* Dilengkapi simulasi pergerakan matahari dan bayangan (`06:00 – 18:00`), efek asap pada panel berstatus *Repair*, aliran energi ke inverter pusat, serta animasi kamera (*fly-to*) saat panel diklik.


* **Klasifikasi 4 Kelas Tindakan (XGBoost)**
* Mengelompokkan kondisi panel ke dalam kelas **Monitor**, **Clean**, **Inspect**, dan **Repair** berdasarkan 10 fitur numerik (`0–1`) serta `inverter_status` (*one-hot encoding*).
* Mendukung prediksi *out-of-fold 5-fold stratified* untuk 500 skenario dataset referensi (menyaring 279 kandidat non-*Monitor*).


* **Dua Mode Pemeringkatan Prioritas (Entropy vs. Bobot Pakar)**
* **Mode Entropy (Otomatis/Objektif):** Menghitung bobot kriteria secara otomatis berdasarkan sebaran data kandidat.
* **Mode Bobot Pakar (Manual/Teknis):** Memungkinkan pengguna mengatur bobot kriteria secara manual, misalnya untuk lebih memprioritaskan `fault_severity` dan `inverter_health`.


* **Transparansi Perhitungan & Analitik**
* Menyediakan jendela **Perhitungan** yang menampilkan tabel bobot ($w_j$), solusi ideal ($A^+$ dan $A^-$), serta rincian jarak $D^+$, $D^-$, dan skor preferensi $C_i$ untuk panel yang dipilih.
* Dilengkapi grafik proporsi status (*Donut Chart*) dan 10 prioritas teratas (*Bar Chart*) menggunakan Chart.js.


* **Simulasi Satu Skenario & Pembuat CSV Manual**
* Pengujian langsung untuk satu panel menggunakan *slider* (`0–1`) beserta panduan skala sensor nyata.
* Pengguna dapat menambahkan beberapa data panel manual ke dalam daftar, lalu mengunduhnya sebagai file `.csv` atau langsung menganalisisnya di Dashboard 4D.


* **Unggah & Ekspor CSV**
* Mendeteksi otomatis pemisah koma (`,`) maupun titik koma (`;`) dari Microsoft Excel, dilengkapi fitur unduh template dan ekspor hasil peringkat ke CSV.



---

## Teknologi yang Digunakan

* **Frontend:** HTML5, CSS3, JavaScript (ES6+ *Client-Side*)
* **UI Framework:** Bootstrap 5.3 & Bootstrap Icons
* **Visualisasi 3D/4D:** Three.js & OrbitControls
* **Visualisasi Grafik:** Chart.js 4.4
* **Metode SPK & ML:** XGBoost (inferensi pohon JSON), Entropy Weighting, TOPSIS

---

## Struktur Proyek

```text
solarguard-4d/
├── index.html      # Struktur antarmuka utama & integrasi model_spk.json
├── style.css       # Tampilan, palet warna, tipografi, dan tata letak responsif
├── app.js          # Engine XGBoost, Entropy-TOPSIS, Three.js 4D, dan Chart.js
└── README.md       # Dokumentasi proyek

```

---

## Cara Menjalankan

### 1. Menjalankan Secara Lokal

1. Unduh atau *clone* repositori ini:
```bash
git clone https://github.com/USERNAME/solarguard-4d.git

```


2. Pastikan isi `model_spk.json` sudah dimasukkan ke dalam variabel `const MODEL` di bagian bawah file `index.html`.
3. Buka `index.html` langsung melalui browser (Chrome, Edge, atau Firefox), atau jalankan memakai ekstensi **Live Server** di Visual Studio Code.

### 2. Publikasi via GitHub Pages

1. Buka menu **Settings** → **Pages** pada repositori GitHub.
2. Pada bagian **Branch**, pilih `main` dan folder `/ (root)`, lalu klik **Save**.
3. Setelah proses selesai, buka aplikasi melalui tautan GitHub Pages yang tersedia.

---

## Format Berkas CSV (Unggah Mandiri)

Jika ingin menguji dataset sendiri lewat menu **Unggah File CSV**, pastikan berkas memenuhi ketentuan berikut:

* Memiliki **12 kolom wajib** (huruf kecil semua):
`scenario_id`, `irradiance_level`, `module_temperature`, `soiling_index`, `inverter_health`, `fault_severity`, `accessibility_score`, `maintenance_cost`, `weather_risk`, `sensor_quality`, `data_gap_rate`, `inverter_status`.
* Nilai untuk 10 fitur numerik berada di rentang **`0` hingga `1**`.
* Kolom `inverter_status` hanya diisi dengan: `normal`, `warning`, atau `degraded`.
* Minimal terdapat **2 skenario non-*Monitor*** agar metode TOPSIS dapat menghitung peringkat prioritas.

---

## Tim Pengembang

Program Studi Teknik Komputer, Fakultas Teknik, Universitas Negeri Makassar:

* Sulfiana
* Ainil Magsurah
* Febrian
