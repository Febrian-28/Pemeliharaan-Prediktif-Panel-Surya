# Sistem Pendukung Keputusan (SPK) Pemeliharaan Panel Surya (PV) Berbasis XGBoost dan TOPSIS

## 1. Deskripsi Proyek

Proyek ini berisi implementasi **Sistem Pendukung Keputusan (SPK)** untuk menentukan tindakan pemeliharaan dan prioritas penanganan pada sistem panel surya (*Photovoltaic*/PV). Sistem menggabungkan pendekatan *Machine Learning* menggunakan algoritma **XGBoost** untuk klasifikasi status tindakan (`Clean`, `Inspect`, `Monitor`, dan `Repair`) serta metode **TOPSIS** (*Technique for Order of Preference by Similarity to Ideal Solution*) untuk melakukan perankingan prioritas kandidat.

Untuk memastikan keakuratan dan transparansi perhitungan, proyek ini dirancang dengan dua pendekatan yang saling memvalidasi:

1. **Perhitungan Manual (`EXCEL_PROJEK.xlsx`):** Perhitungan metode TOPSIS secara bertahap menggunakan Microsoft Excel sebagai acuan verifikasi rumus.
2. **Perhitungan Sistem (`sistem/` dan `web.spk/`):** Otomatisasi pemodelan XGBoost, perhitungan TOPSIS, validasi perbandingan hasil menggunakan Python, serta implementasi antarmuka aplikasi berbasis web (HTML, CSS, dan JavaScript).

## 2. Tujuan

Tujuan dari proyek ini adalah:

* Melakukan eksplorasi dan prapemrosesan data kondisi panel surya (PV).
* Membangun model klasifikasi menggunakan **XGBoost** untuk memprediksi kelas tindakan pemeliharaan (`Clean`, `Inspect`, `Monitor`, `Repair`).
* Menentukan urutan prioritas penanganan kandidat menggunakan metode **TOPSIS**.
* **Memvalidasi hasil perhitungan sistem** dengan membandingkannya terhadap **perhitungan manual di Excel** untuk memastikan tidak ada kesalahan logika atau rumus.
* Mengekspor model ke format JSON dan mengimplementasikannya ke dalam aplikasi web SPK yang mudah digunakan.

## 3. Dataset

### Sumber dataset

Dataset yang digunakan dalam proyek ini diperoleh dari repositori terbuka Zenodo dan dapat diakses melalui tautan berikut:

* **Tautan Dataset:** [Zenodo Record 18225566](https://zenodo.org/records/18225566)

### Struktur dan isi dataset

Dataset yang digunakan tersimpan di dalam folder `sistem/` dengan rincian berkas sebagai berikut:

| Nama Berkas | Kegunaan |
| ----- | ----- |
| `eaai_pv_public_subset_1.csv` | Dataset utama kondisi panel surya dalam format CSV |
| `eaai_pv_public_subset.xlsx` | Versi Excel dari dataset untuk kebutuhan inspeksi dan perhitungan manual |
| `data_dictionary.csv` | Kamus data yang menjelaskan arti setiap kolom dan fitur pada dataset |

Fitur-fitur pada dataset (seperti `fault_severity` dan parameter operasional lainnya) digunakan untuk memprediksi empat kelas tindakan: **Clean**, **Inspect**, **Monitor**, dan **Repair**.

## 4. Metode dan Alur Pengolahan

### 4.1 Eksplorasi dan prapemrosesan data

Tahap awal dijalankan melalui `eksplorasi_data.ipynb` dan `preprocess.py` untuk memahami distribusi status, melihat korelasi antarfitur, mendeteksi *outlier* melalui *boxplot*, serta menyiapkan data bersih sebelum masuk ke tahap pemodelan.

### 4.2 Klasifikasi dengan XGBoost dan ekspor model

Pemodelan dilakukan melalui `model_xgboost.ipynb` untuk melatih model klasifikasi dan mengevaluasinya menggunakan *confusion matrix* (`confusion_matrix_xgboost.png`). Hasil prediksi disimpan pada `hasil_prediksi_xgboost.csv`.

Selanjutnya, skrip `export_model.py` mengekspor struktur pohon keputusan (*decision trees*) dari model XGBoost ke dalam file `model_spk.json` agar dapat dibaca dan dijalankan langsung di sisi *frontend* web tanpa memerlukan server Python.

### 4.3 Perankingan prioritas dengan TOPSIS

Kandidat yang telah diseleksi (`kandidat_topsis1.csv`) diperingkat menggunakan metode TOPSIS melalui tahapan:

1. Pembentukan matriks keputusan dan normalisasi matriks.
2. Pembentukan matriks keputusan ternormalisasi terbobot.
3. Penentuan solusi ideal positif ($A^+$) dan solusi ideal negatif ($A^-$).
4. Perhitungan jarak setiap alternatif terhadap solusi ideal positif ($D^+$) dan negatif ($D^-$).
5. Perhitungan nilai preferensi ($V_i$) untuk menentukan urutan peringkat akhir.

### 4.4 Perbandingan Perhitungan Manual (Excel) dan Sistem

Salah satu bagian penting dalam proyek ini adalah pembuktian bahwa perhitungan otomatis pada sistem sesuai dengan perhitungan manual. Alur penjelasannya adalah sebagai berikut:

* **Perhitungan Manual (`EXCEL_PROJEK.xlsx`):** Seluruh tahapan rumus TOPSIS (mulai dari normalisasi hingga nilai preferensi $V_i$ dan peringkat) dihitung secara transparan menggunakan formula Excel pada data kandidat.
* **Perhitungan Sistem (`buat_spk.py` & `web.spk/app.js`):** Rumus yang sama diimplementasikan ke dalam kode Python dan JavaScript agar perhitungan dapat berjalan otomatis dan cepat.
* **Validasi Perbandingan (`bandingkan_topsis.ipynb`):** Notebook ini digunakan untuk menyandingkan hasil perhitungan manual dari Excel dengan hasil keluaran sistem Python. Aspek yang dibandingkan meliputi kesesuaian nilai preferensi ($V_i$), selisih pembulatan desimal, serta konsistensi urutan peringkat (ranking) antar keduanya.

Dengan adanya tahap validasi ini, aplikasi web SPK dapat dipastikan menghasilkan keputusan yang identik dengan perhitungan matematis secara manual.

## 5. Struktur Folder

Struktur utama *workspace* proyek terdiri dari dua folder utama, yaitu `web.spk/` untuk antarmuka pengguna dan `sistem/` untuk pengolahan data, pemodelan, serta validasi:

```text
Workspace/
├── web.spk/
│   ├── index.html                    # Halaman utama aplikasi web SPK
│   ├── style.css                     # Tampilan antarmuka web
│   ├── app.js                        # Logika prediksi & TOPSIS di sisi browser
│   ├── catatan                       # Referensi struktur JSON model (kelas & trees)
│   └── README.md                     # Dokumentasi proyek
└── sistem perhitungan/
    ├── eksplorasi_data.ipynb         # Analisis data eksploratif (EDA)
    ├── preprocess.py                 # Skrip prapemrosesan data
    ├── model_xgboost.ipynb           # Pelatihan & evaluasi model XGBoost
    ├── export_model.py               # Ekspor model XGBoost ke format JSON
    ├── buat_spk.py                   # Skrip pembangkit logika/halaman SPK
    ├── bandingkan_topsis.ipynb       # Validasi perbandingan TOPSIS Manual vs Sistem
    ├── EXCEL_PROJEK.xlsx             # Perhitungan manual TOPSIS di Excel
    ├── eaai_pv_public_subset_1.csv   # Dataset utama (CSV)
    ├── eaai_pv_public_subset.xlsx    # Dataset utama (Excel)
    ├── data_dictionary.csv           # Kamus data fitur
    ├── hasil_prediksi_xgboost.csv    # Keluaran prediksi kelas XGBoost
    ├── kandidat_topsis1.csv          # Data kandidat untuk perankingan TOPSIS
    ├── model_spk.json                # Model XGBoost hasil ekspor (JSON)
    ├── spk.html                      # Prototipe halaman SPK
    ├── style.css                     # Stylesheet prototipe SPK
    ├── eda_boxplot_fitur_utama.png   # Visualisasi boxplot fitur
    ├── eda_distribusi_status.png     # Visualisasi distribusi kelas/status
    ├── eda_korelasi_fitur.png        # Visualisasi korelasi antarfitur
    └── confusion_matrix_xgboost.png  # Visualisasi evaluasi model XGBoost
```

## 6. Perangkat dan Library

Proyek ini menggunakan perangkat lunak dan *library* berikut:

| Perangkat / Library | Kegunaan |
| ----- | ----- |
| Python (3.8+) | Bahasa pemrograman utama untuk pengolahan data dan pemodelan |
| Pandas & NumPy | Manipulasi data tabular, perhitungan matriks TOPSIS, dan pembacaan CSV/Excel |
| XGBoost & scikit-learn | Pelatihan model klasifikasi dan evaluasi *confusion matrix* |
| Matplotlib / Seaborn | Pembuatan grafik EDA dan visualisasi evaluasi |
| Jupyter Notebook | Menjalankan eksperimen EDA, pemodelan, dan perbandingan TOPSIS |
| Microsoft Excel | Menjalankan dan memeriksa perhitungan manual (`EXCEL_PROJEK.xlsx`) |
| HTML, CSS, JavaScript | Menjalankan antarmuka aplikasi web SPK pada browser (`web.spk/`) |

## 7. Panduan Menjalankan Program

### A. Menjalankan Pemodelan & Validasi Sistem (Python)

1. Masuk ke folder `sistem perhitungan/` melalui terminal.
2. Pastikan *library* Python yang dibutuhkan sudah terpasang:

```bash
pip install pandas numpy scikit-learn xgboost matplotlib seaborn openpyxl jupyter
```

3. Jalankan Jupyter Notebook:

```bash
jupyter notebook
```

4. Jalankan notebook secara berurutan:
   * `eksplorasi_data.ipynb` untuk melihat EDA.
   * `model_xgboost.ipynb` untuk melatih model dan menghasilkan prediksi.
   * Jalankan `python export_model.py` jika ingin memperbarui file `model_spk.json`.
   * `bandingkan_topsis.ipynb` untuk melihat hasil perbandingan antara perhitungan sistem dan perhitungan manual Excel.

### B. Memeriksa Perhitungan Manual (Excel)

Buka file `sistem perhitungan /EXCEL_PROJEK.xlsx` menggunakan Microsoft Excel atau LibreOffice Calc untuk melihat rincian rumus, matriks normalisasi, pembobotan, hingga peringkat akhir secara manual.

### C. Menjalankan Aplikasi Web SPK

1. Masuk ke folder `web.spk/`.
2. Buka file `index.html` langsung melalui browser (Google Chrome, Edge, atau Firefox), atau gunakan ekstensi **Live Server** di Visual Studio Code agar pemuatan file berjalan optimal.

## 8. Hasil yang Dihasilkan

Proses analisis dan pengembangan sistem ini menghasilkan:

1. **Visualisasi EDA:** Grafik distribusi status (`eda_distribusi_status.png`), korelasi fitur (`eda_korelasi_fitur.png`), dan sebaran fitur utama (`eda_boxplot_fitur_utama.png`).
2. **Evaluasi Model:** *Confusion matrix* XGBoost (`confusion_matrix_xgboost.png`) dan file prediksi (`hasil_prediksi_xgboost.csv`).
3. **Model Siap Pakai:** File `model_spk.json` yang dapat diintegrasikan langsung ke aplikasi web.
4. **Validasi TOPSIS:** Bukti kesesuaian hasil perankingan antara perhitungan manual (`EXCEL_PROJEK.xlsx`) dan sistem (`bandingkan_topsis.ipynb`).
5. **Aplikasi Web SPK:** Antarmuka interaktif pada folder `web.spk/` untuk mendukung pengambilan keputusan secara praktis.

## 9. Catatan Penggunaan dan Batasan

* **Selisih Pembulatan:** Pada perbandingan antara Excel (`EXCEL_PROJEK.xlsx`) dan Python (`bandingkan_topsis.ipynb`), perbedaan angka yang sangat kecil di belakang koma (misalnya pada desimal ke-4 atau lebih) merupakan hal wajar akibat perbedaan presisi *floating-point*, selama urutan peringkat (ranking) tetap konsisten.
* **Struktur Path:** Jangan memindahkan file dataset atau `model_spk.json` keluar dari foldernya tanpa menyesuaikan *path* pada skrip Python atau `app.js`.
* **Pembaruan Model:** Jika dataset diubah dan model dilatih ulang di `model_xgboost.ipynb`, jalankan kembali `export_model.py` agar model yang dipakai di aplikasi web ikut terbarui.

## 10. Penutup

Proyek ini menggabungkan kekuatan prediksi *Machine Learning* (XGBoost) dan ketepatan perankingan multikriteria (TOPSIS) untuk mendukung keputusan pemeliharaan panel surya. Dengan menyertakan perhitungan manual Excel sebagai pembanding sistem, proyek ini memastikan bahwa setiap hasil rekomendasi yang ditampilkan pada aplikasi web bersifat transparan, tervalidasi, dan dapat dipertanggungjawabkan.
