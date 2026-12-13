# Tubes NLP Kelompok 12: Stopword, Stemming, dan Negasi pada SmSA

**Dampak Stopword Removal dan Stemming terhadap Klasifikasi Sentimen Berbahasa Indonesia: Analisis Peran Kata Negasi pada Dataset SmSA**

Tugas Besar Natural Language Processing (CAK4NBB3), tema B1, Kelompok 12, Universitas Telkom.

| Anggota | NIM | Bagian |
|---|---|---|
| Muhammad Rakha Pratama | 103012300131 | Data dan preprocessing |
| Muhammad Abdillah Hafizh | 103012300369 | Pemodelan |
| Fakhrizqi Azka Pratama | 103012400265 | Evaluasi dan analisis |

> **Mulai dari sini:** buka [`notebooks/01_data_preprocessing.ipynb`](notebooks/01_data_preprocessing.ipynb) untuk melihat seluruh tahap data dan preprocessing langkah demi langkah, lengkap dengan tabel dan grafik. Data siap pakai ada di [`data/processed/smsa_k0_k3.csv`](data/processed/smsa_k0_k3.csv) (penjelasan kolom di [bagian 5](#5-data-siap-pakai-smsa_k0_k3csv)).

---

## Daftar isi

1. [Status pengerjaan](#1-status-pengerjaan)
2. [Ringkasan penelitian](#2-ringkasan-penelitian)
3. [Isi repositori](#3-isi-repositori)
4. [Cara menjalankan](#4-cara-menjalankan)
5. [Data siap pakai: `smsa_k0_k3.csv`](#5-data-siap-pakai-smsa_k0_k3csv)
6. [Aturan preprocessing K0–K3](#6-aturan-preprocessing-k0k3)
7. [Temuan dari tahap data](#7-temuan-dari-tahap-data)
8. [Langkah berikutnya per anggota](#8-langkah-berikutnya-per-anggota)
9. [Alur kerja Git](#9-alur-kerja-git)
10. [FAQ](#10-faq)

---

## 1. Status pengerjaan

| Tahap | Penanggung jawab | Status |
|---|---|---|
| Persiapan dan pemeriksaan data | Rakha | ✅ Selesai |
| Preprocessing K0–K3 dan kamus stemming | Rakha | ✅ Selesai |
| Penanda kalimat bernegasi | Rakha | ✅ Selesai |
| Draf laporan akhir (BAB I–V, terisi sampai tahap data) | Rakha | ✅ Selesai |
| Pipeline TF-IDF + LR dan pemilihan C | Abdillah | ⏳ Belum |
| Evaluasi, paired bootstrap, McNemar, analisis kesalahan | Fakhrizqi | ⏳ Belum |
| Pembahasan, kesimpulan, presentasi | Semua | ⏳ Belum |

---

## 2. Ringkasan penelitian

**Masalah.** Daftar stopword Sastrawi ikut menghapus kata negasi (`tidak`, `belum`, `nggak`, `tanpa`), sehingga "kamera nya tidak bagus" berubah menjadi "kamera nya bagus".

**Pertanyaan.** Pada klasifikasi sentimen SmSA dengan TF-IDF + Logistic Regression, apakah stopword removal dan stemming Sastrawi mengubah macro-F1, dan apakah penurunannya (jika ada) disebabkan oleh terhapusnya kata negasi?

**Kondisi yang dibandingkan:**

| Kode | Kondisi | Menguji |
|---|---|---|
| B0 | Kelas mayoritas (selalu "positif") | Batas bawah |
| K0 | Raw (huruf kecil saja) | Acuan |
| K1 | Stopword removal Sastrawi | H1, H3 |
| K2 | Stopword removal, 4 kata negasi disimpan | H2 |
| K3 | Stemming Sastrawi | H4 |

**Hipotesis:**
- **H1**: K1 < K0.
- **H2**: K2 setara K0 dan K2 > K1.
- **H3**: penurunan K1 terhadap K0 lebih besar pada kalimat bernegasi.
- **H4**: K3 setara K0.

**Aturan keputusan** (selisih macro-F1, paired bootstrap 1.000×, interval 95%):
- **berbeda** jika interval tidak memuat nol;
- **setara** jika seluruh interval di dalam ±2 poin;
- selain itu **tidak dapat disimpulkan**.

Detail lengkap ada di proposal (`docs/proposal/`) dan draf laporan (`docs/laporan/`).

---

## 3. Isi repositori

```
TUBESNLP/
├── README.md                     ← file ini
├── requirements.txt              ← versi pustaka (wajib dipakai semua anggota)
├── notebooks/
│   └── 01_data_preprocessing.ipynb   ← ⭐ SELURUH tahap data & preprocessing (dengan output)
├── src/
│   ├── make_final_report.py      ← membuat docs/laporan/Laporan_Akhir_*.docx dari data_stats.json
│   └── make_report.py            ← membuat docs/laporan/Laporan_DataPreprocessing_*.docx
├── data/
│   ├── raw/                      ← SmSA asli dari IndoNLU (train/valid/test_preprocess.tsv)
│   └── processed/
│       ├── smsa_k0_k3.csv        ← ⭐ DATA SIAP PAKAI untuk pemodelan & evaluasi
│       └── stem_dict.json        ← kamus stemming (cache, jangan dihapus)
├── reports/
│   └── data_stats.json           ← semua angka statistik data (dipakai laporan)
├── results/                      ← tempat hasil pemodelan & evaluasi (lihat bagian 8)
└── docs/
    ├── proposal/                 ← proposal (docx + 2 versi PDF)
    └── laporan/
        ├── Laporan_Akhir_TubesNLP_B1_Kelompok12.docx       ← draf laporan akhir
        └── Laporan_DataPreprocessing_Kelompok12.docx       ← laporan khusus bagian data
```

---

## 4. Cara menjalankan

Butuh Python 3.11 ke atas (dikembangkan dengan Python 3.13 di Windows).

```powershell
git clone https://github.com/rkhplace/TUBESNLP.git
cd TUBESNLP
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

Di macOS atau Linux, ganti `.venv\Scripts\python` dengan `.venv/bin/python`.

### Tahap data & preprocessing: `notebooks/01_data_preprocessing.ipynb`

**Cukup dibaca:** notebook sudah berisi semua output (tabel, grafik, contoh), jadi bisa langsung dibuka di GitHub tanpa menjalankan apa pun.

**Data hasilnya juga sudah ada di repo**, jadi notebook tidak wajib dijalankan. Kalau ingin menjalankan ulang, pilih salah satu cara:

- **Google Colab** (tanpa install apa pun): [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/rkhplace/TUBESNLP/blob/main/notebooks/01_data_preprocessing.ipynb). Klik **Runtime → Run all**. Sel pertama otomatis meng-clone repo dan meng-install Sastrawi.
- **VS Code / Jupyter lokal:** buka notebook, pilih kernel `.venv`, lalu **Run All**.
- **Terminal:**
  ```powershell
  .venv\Scripts\python -m nbconvert --execute --to notebook --inplace notebooks\01_data_preprocessing.ipynb
  ```

Catatan:
- Kamus stemming sudah ada, jadi seluruh notebook selesai dalam kurang dari 1 menit. Tanpa `stem_dict.json`, stemming ulang butuh sekitar 22 menit.
- Notebook mengecek checksum SHA-256 data mentah dan memberi peringatan kalau berkasnya berbeda.
- Hasilnya deterministik: menjalankan ulang menghasilkan `smsa_k0_k3.csv` dan `data_stats.json` yang identik byte per byte.

Membuat ulang laporan dari statistik terbaru:

```powershell
.venv\Scripts\python src\make_final_report.py
```

Setelah dibuka di Word, klik kanan daftar isi lalu pilih **Update Field**.

---

## 5. Data siap pakai: `smsa_k0_k3.csv`

Satu baris per kalimat, total 12.760 baris (semua split).

| Kolom | Isi |
|---|---|
| `id` | Nomor baris. Latih 0–10999, validasi 11000–12259, uji 12260–12759 |
| `split` | `train` / `valid` / `test` (split resmi IndoNLU) |
| `eval` | `True` untuk **data evaluasi**: validasi tanpa 14 teks yang bocor dari data latih, ditambah data uji, total **1.746** kalimat |
| `label` | `positive` / `negative` / `neutral` |
| `neg_lengkap` | `True` jika memuat salah satu dari 10 kata negasi: tidak, belum, nggak, enggak, gak, ga, bukan, tak, jangan, tanpa (definisi proposal) |
| `neg_sastrawi` | `True` jika memuat salah satu dari 4 kata negasi yang **dihapus** Sastrawi: tidak, belum, nggak, tanpa |
| `text_K0` … `text_K3` | Teks tiap kondisi: sudah huruf kecil, token dipisah spasi |

**Ukuran data:**

| Data | Jumlah | Positif | Negatif | Netral |
|---|---:|---:|---:|---:|
| Latih (`split == "train"`) | 11.000 | 58,3% | 31,2% | 10,4% |
| Evaluasi (`eval == True`) | 1.746 | 53,6% | 34,0% | 12,4% |
| ↳ validasi bersih | 1.246 | | | |
| ↳ uji | 500 | 41,6% | 40,8% | 17,6% |

**Contoh membaca data dengan setting TF-IDF yang sama dengan proposal:**

```python
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

df = pd.read_csv("data/processed/smsa_k0_k3.csv")
train = df[df["split"] == "train"]
evaluasi = df[df["eval"]]

kondisi = "K1"  # ganti: K0, K1, K2, K3
vec = TfidfVectorizer(
    ngram_range=(1, 2), min_df=2, sublinear_tf=True,
    lowercase=False,          # teks sudah huruf kecil
    tokenizer=str.split,      # WAJIB: tokenisasi sama dengan preprocessing
    token_pattern=None,
)
X_train = vec.fit_transform(train[f"text_{kondisi}"])
X_eval = vec.transform(evaluasi[f"text_{kondisi}"])
y_train, y_eval = train["label"], evaluasi["label"]
```

> ⚠️ **Jangan** memakai `token_pattern` bawaan scikit-learn. Pola bawaan itu membuang token satu huruf dan tanda baca, sehingga tokenisasi berbeda dari preprocessing.

Jumlah fitur yang seharusnya muncul (dilatih di data latih): K0 41.957 · K1 34.045 · K2 34.472 · K3 39.836. Kalau angkanya berbeda, setting TF-IDF-nya belum sama.

---

## 6. Aturan preprocessing K0–K3

Semua kondisi diterapkan langsung ke teks raw, tidak ditumpuk.

- **K0**: huruf kecil, lalu pecah berdasarkan spasi.
- **K1**: K0 tanpa token yang ada di daftar stopword Sastrawi 1.0.1 (123 kata unik). Menghapus 23,2% token latih.
- **K2**: seperti K1, tetapi `tidak`, `belum`, `nggak`, `tanpa` tidak dihapus. Menghapus 21,9% token latih.
- **K3**: setiap token K0 diganti bentuk dasarnya oleh stemmer Sastrawi. Token yang hasil stem-nya kosong (tanda baca) atau terpecah jadi beberapa kata (`07.00`, `tiket.com`) dibiarkan utuh, sehingga **jumlah token K3 = K0**.

Contoh (data evaluasi, label negatif):

| | Teks |
|---|---|
| K0 | saya tidak suka ayam . saya lindas ayam itu |
| K1 | suka ayam . lindas ayam |
| K2 | tidak suka ayam . lindas ayam |
| K3 | saya tidak suka ayam . saya lindas ayam itu |

---

## 7. Temuan dari tahap data

1. **Semua angka data di proposal cocok** dengan hasil hitung ulang (ukuran split, 14 teks bocor, 1.746 data evaluasi, 706 kalimat bernegasi, B0 = accuracy 53,6% / macro-F1 23,3%).
2. **K1 membuat 119 teks latih (267 baris) identik padahal labelnya berlawanan.** Contohnya "bagus" (positif) dan "tidak bagus" (negatif) sama-sama menjadi "bagus". Di K2 jumlahnya **0**, di K3 hanya 1. Ini bukti awal mekanisme H1/H2, tetapi belum menguji hipotesisnya.
3. **Usulan untuk H3: pakai kolom `neg_sastrawi`.** Dari 706 kalimat evaluasi yang bernegasi menurut `neg_lengkap`, 109 hanya memuat negasi yang tidak dihapus Sastrawi ("bukan", "tak", "jangan"). Negasi kalimat-kalimat itu tetap utuh di K1, jadi kalau ikut dihitung, efek H3 jadi tercampur. Dengan `neg_sastrawi` ada 597 kalimat bernegasi dan 1.149 tanpa negasi. Laporkan juga hasil dengan `neg_lengkap` sebagai pembanding.
4. **Bentuk negasi tidak baku bukan masalah.** "gak" dan "tdk" tidak muncul sama sekali, "ga" 1 kali, "enggak" 74 kali. Semuanya tidak ada di daftar stopword Sastrawi, jadi tidak pernah dihapus.
5. **Koreksi redaksi proposal.** Yang benar "58 teks muncul lebih dari sekali (67 baris duplikat)", bukan "67 teks".

Penjelasan lengkap ada di BAB IV draf laporan akhir.

---

## 8. Langkah berikutnya per anggota

### Abdillah (pemodelan)

1. Buat notebook `notebooks/02_pemodelan.ipynb` (ikuti gaya notebook 01: penjelasan per langkah, tabel, dan grafik). Untuk setiap kondisi K0–K3:
   - TF-IDF sesuai bagian 5;
   - `LogisticRegression(solver="lbfgs", max_iter=1000, random_state=42)` (multinomial, tanpa `class_weight`);
   - pilih `C ∈ {0.01, 0.1, 1, 10, 100, 1000, 10000}` dengan `StratifiedKFold(n_splits=5, shuffle=True, random_state=42)` **pada data latih saja**, skor `f1_macro`;
   - latih ulang di seluruh data latih dengan C terbaik, lalu prediksi data evaluasi.
2. Simpan hasil (format usulan, supaya Fakhrizqi bisa langsung memakai):
   - `results/cv_results.csv`: kolom `kondisi, C, fold, f1_macro`;
   - `results/predictions.csv`: kolom `id, label, pred_B0, pred_K0, pred_K1, pred_K2, pred_K3`, hanya untuk baris `eval == True`. Kolom `id` sama dengan id di `smsa_k0_k3.csv`.
3. Isi **Subbab 4.8** di laporan akhir: C terbaik, macro-F1 CV, waktu.

### Fakhrizqi (evaluasi)

1. Buat notebook `notebooks/03_evaluasi.ipynb` yang membaca `results/predictions.csv` dan `data/processed/smsa_k0_k3.csv` (gabungkan lewat `id`).
2. Hitung macro-F1, accuracy, dan F1 per kelas untuk B0 dan K0–K3. Hitung juga terpisah untuk `split == "valid"` dan `split == "test"`.
3. Paired bootstrap 1.000×, seed 42, untuk selisih K1−K0, K2−K0, K2−K1, dan K3−K0, ditambah uji McNemar.
4. H3: selisih (K1−K0) pada kalimat `neg_sastrawi == True` dikurangi selisih (K1−K0) pada kalimat `neg_sastrawi == False`, diuji dengan bootstrap. Ulangi dengan `neg_lengkap` sebagai pembanding.
5. Ulangi perbandingan utama dengan unigram saja (ancaman validitas 9.1 di proposal).
6. Isi **Subbab 4.9** dan **BAB V** di laporan akhir.

### Semua

- Lengkapi bagian bertanda kuning di `docs/laporan/Laporan_Akhir_TubesNLP_B1_Kelompok12.docx`.
- Review kode anggota lain lewat pull request (bagian 9).

---

## 9. Alur kerja Git

1. **Jangan commit langsung ke `main`.** Buat branch sendiri:
   ```powershell
   git checkout -b pemodelan        # atau: evaluasi
   ```
2. Commit kecil-kecil dengan pesan yang jelas, misalnya `Add TF-IDF + LR training script`.
3. Push branch, lalu buka **Pull Request** ke `main` di GitHub. Minta satu anggota lain me-review.
4. Sebelum mulai kerja, ambil perubahan terbaru:
   ```powershell
   git checkout main
   git pull
   ```

**Catatan file Word.** Git tidak bisa menggabungkan dua versi `.docx`. Supaya tidak bentrok, edit laporan bergantian (kabari di grup sebelum mengedit), atau tulis bagian masing-masing di Google Docs lalu salin ke docx oleh satu orang.

**Yang jangan di-commit:** `.venv/` dan `__pycache__/` (sudah diatur di `.gitignore`).

---

## 10. FAQ

**Kenapa data evaluasi gabungan validasi + uji, bukan uji saja?**
Dengan 500 kalimat uji saja, setengah lebar interval bootstrap sekitar 2,4–3,1 poin, terlalu lebar untuk batas kesetaraan ±2 poin. Dengan 1.746 kalimat, angkanya turun menjadi 1,2–1,6 poin. C dipilih dengan CV di data latih, jadi data validasi memang tidak dipakai untuk tuning.

**Boleh pakai data validasi untuk memilih C?**
Tidak. C dipilih hanya dengan 5-fold CV di data latih, sesuai proposal.

**Kenapa ada 14 teks validasi yang dibuang?**
Teks itu persis sama dengan teks di data latih (kebocoran). Kolom `eval` sudah mengecualikannya.

**Saya mengubah aturan preprocessing di notebook 01. Apa yang harus dilakukan?**
Jalankan ulang notebook 01 (Run All) dan `src/make_final_report.py`, lalu commit notebook, CSV, `data_stats.json`, dan laporan yang berubah. Kabari kelompok, karena hasil pemodelan harus diulang.

**Notebook di GitHub tidak tampil atau terpotong.**
GitHub kadang gagal merender notebook besar. Buka lewat tombol "Open in Colab" di bagian 4, atau lewat [nbviewer](https://nbviewer.org/github/rkhplace/TUBESNLP/blob/main/notebooks/01_data_preprocessing.ipynb).

**Sebelum commit notebook, apa yang perlu diperhatikan?**
Jalankan **Run All** dari awal supaya urutan output rapi. Jangan commit notebook yang setengah jalan atau berisi error.

**Muncul `PERINGATAN: checksum ... berbeda`.**
Berkas di `data/raw/` bukan versi yang dipakai kelompok. Ambil ulang dari repo ini (`git checkout -- data/raw`).

**Kenapa ada dua penanda negasi?**
Lihat bagian 7 poin 3. `neg_sastrawi` untuk uji H3 utama, `neg_lengkap` sebagai pembanding sesuai definisi proposal.

---

Sumber data: [IndoNLU SmSA](https://github.com/IndoNLP/indonlu/tree/master/dataset/smsa_doc-sentiment-prosa) (Purwarianti & Crisdayanti, 2019; Wilie et al., 2020). Stopword dan stemmer: [PySastrawi 1.0.1](https://github.com/har07/PySastrawi).
