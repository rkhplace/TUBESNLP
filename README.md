# Tubes NLP Kelompok 12: Stopword, Stemming, dan Negasi pada SmSA

**Dampak Stopword Removal dan Stemming terhadap Klasifikasi Sentimen Berbahasa Indonesia: Analisis Peran Kata Negasi pada Dataset SmSA**

Tugas Besar Natural Language Processing (CAK4NBB3), tema B1, Kelompok 12, Universitas Telkom.

| Anggota | NIM | Bagian |
|---|---|---|
| Muhammad Rakha Pratama | 103012300131 | Data dan preprocessing |
| Muhammad Abdillah Hafizh | 103012300369 | Pemodelan |
| Fakhrizqi Azka Pratama | 103012400265 | Evaluasi dan analisis |

> **Mulai dari sini:** buka [`notebooks/tubes_nlp.ipynb`](notebooks/tubes_nlp.ipynb). **Seluruh pekerjaan kelompok ada di satu notebook ini**, langkah demi langkah, lengkap dengan tabel dan grafik: data dan preprocessing (bagian 1–14), pemodelan (bagian 15–21), lalu evaluasi (bagian 22–30). Data siap pakai ada di [`data/processed/smsa_k0_k3.csv`](data/processed/smsa_k0_k3.csv) (penjelasan kolom di [bagian 5](#5-data-siap-pakai-smsa_k0_k3csv)), hasil pemodelan dan evaluasi di [`results/`](results/), dan laporan akhir di [`docs/laporan/`](docs/laporan/Laporan_Akhir_TubesNLP_B1_Kelompok12_FINAL.pdf).

---

## Daftar isi

1. [Pembagian tugas](#1-pembagian-tugas)
2. [Ringkasan penelitian](#2-ringkasan-penelitian)
3. [Isi repositori](#3-isi-repositori)
4. [Cara menjalankan](#4-cara-menjalankan)
5. [Data siap pakai: `smsa_k0_k3.csv`](#5-data-siap-pakai-smsa_k0_k3csv)
6. [Aturan preprocessing K0–K3](#6-aturan-preprocessing-k0k3)
7. [Temuan dari tahap data](#7-temuan-dari-tahap-data)
8. [Hasil pemodelan dan evaluasi](#8-hasil-pemodelan-dan-evaluasi)
9. [FAQ](#9-faq)

---

## 1. Pembagian tugas

| Tugas | Penanggung jawab |
|---|---|
| Persiapan data, pemeriksaan data, preprocessing K0–K3, dan penanda negasi | Rakha |
| Pipeline TF-IDF + LR dan pemilihan C | Abdillah |
| Evaluasi, paired bootstrap, McNemar, dan analisis kesalahan | Fakhrizqi |
| Pembahasan, kesimpulan, dan presentasi | Semua anggota |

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

Detail lengkap ada di proposal (`docs/proposal/`) dan laporan akhir (`docs/laporan/`).

---

## 3. Isi repositori

```
TUBESNLP/
├── README.md                     ← file ini
├── requirements.txt              ← versi pustaka (wajib dipakai semua anggota)
├── notebooks/
│   ├── tubes_nlp.ipynb           ← ⭐ SATU notebook untuk SEMUA tahap: data, preprocessing, pemodelan, evaluasi (dengan output)
│   └── 01_data_preprocessing.ipynb   ← versi terpisah khusus tahap data (isinya sudah ada di tubes_nlp.ipynb)
├── src/
│   ├── make_final_report.py      ← pembuat kerangka awal laporan (bukan laporan final)
│   └── make_report.py            ← membuat docs/laporan/Laporan_DataPreprocessing_*.docx
├── data/
│   ├── raw/                      ← SmSA asli dari IndoNLU (train/valid/test_preprocess.tsv)
│   └── processed/
│       ├── smsa_k0_k3.csv        ← ⭐ DATA SIAP PAKAI untuk pemodelan & evaluasi
│       └── stem_dict.json        ← kamus stemming (cache, jangan dihapus)
├── reports/
│   └── data_stats.json           ← semua angka statistik data (dipakai laporan)
├── results/                      ← hasil pemodelan & evaluasi (lihat bagian 8)
│   ├── cv_results.csv            ← macro-F1 tiap fold CV (4 kondisi × 7 C × 5 fold)
│   ├── predictions.csv           ← ⭐ prediksi B0 dan K0–K3 untuk data evaluasi (input tahap evaluasi)
│   ├── model_summary.json        ← C terbaik, macro-F1 CV, jumlah fitur, waktu (Subbab 4.8)
│   ├── eval_metrics.csv          ← macro-F1, accuracy, F1 per kelas (gabungan, validasi, uji)
│   ├── bootstrap_results.csv     ← selisih antar-kondisi, interval 95%, McNemar
│   ├── h3_results.csv            ← uji H3 (difference-in-differences)
│   ├── predictions_unigram.csv   ← prediksi model unigram (uji ketahanan)
│   └── eval_summary.json         ← ringkasan seluruh hasil evaluasi
└── docs/
    ├── proposal/                 ← proposal (docx + 2 versi PDF)
    └── laporan/
        ├── Laporan_Akhir_TubesNLP_B1_Kelompok12_FINAL.pdf  ← ⭐ LAPORAN AKHIR (PDF)
        ├── Laporan_Akhir_TubesNLP_B1_Kelompok12_FINAL.docx ← ⭐ LAPORAN AKHIR (Word)
        ├── Laporan_Akhir_TubesNLP_B1_Kelompok12.docx       ← kerangka awal (arsip)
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

### Notebook: `notebooks/tubes_nlp.ipynb`

Satu notebook berisi seluruh tahap, berurutan:

| Bagian | Isi | Penanggung jawab |
|---|---|---|
| 1–14 | Data dan preprocessing K0–K3 | Rakha |
| 15–21 | Pemodelan TF-IDF + LR, pemilihan C, prediksi | Abdillah |
| 22–30 | Evaluasi dan uji hipotesis | Fakhrizqi |

**Cukup dibaca:** notebook sudah berisi semua output (tabel, grafik, contoh), jadi bisa langsung dibuka di GitHub tanpa menjalankan apa pun.

**Data dan hasil pemodelan juga sudah ada di repo**, jadi notebook tidak wajib dijalankan. Kalau ingin menjalankan ulang, pilih salah satu cara:

- **Google Colab** (tanpa install apa pun): [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/rkhplace/TUBESNLP/blob/main/notebooks/tubes_nlp.ipynb). Klik **Runtime → Run all**. Sel pertama otomatis meng-clone repo dan meng-install Sastrawi.
- **VS Code / Jupyter lokal:** buka notebook, pilih kernel `.venv`, lalu **Run All**.
- **Terminal:**
  ```powershell
  .venv\Scripts\python -m nbconvert --execute --to notebook --inplace notebooks\tubes_nlp.ipynb
  ```

Catatan:
- Kamus stemming sudah ada, jadi tahap data selesai dalam kurang dari 1 menit. Tanpa `stem_dict.json`, stemming ulang butuh sekitar 22 menit. Tahap pemodelan (140 model CV + 4 model akhir) butuh sekitar 1 menit di CPU.
- Bagian pemodelan (15 dst.) bisa dijalankan sendiri tanpa bagian 1–14, asalkan `smsa_k0_k3.csv` sudah ada.
- Notebook mengecek checksum SHA-256 data mentah dan memberi peringatan kalau berkasnya berbeda.
- Hasilnya deterministik: menjalankan ulang menghasilkan `smsa_k0_k3.csv`, `data_stats.json`, `cv_results.csv`, dan `predictions.csv` yang identik. Hanya angka waktu di `model_summary.json` yang bisa sedikit berbeda.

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
2. **K1 membuat 119 teks latih (267 baris) identik padahal labelnya berlawanan.** Contohnya "bagus" (positif) dan "tidak bagus" (negatif) sama-sama menjadi "bagus". Di K2 jumlahnya **0**, di K3 hanya 1. Ini menunjukkan mekanisme di balik H1/H2; uji hipotesisnya ada di bagian 8.
3. **H3 diuji dengan kolom `neg_sastrawi`.** Dari 706 kalimat evaluasi yang bernegasi menurut `neg_lengkap`, 109 hanya memuat negasi yang tidak dihapus Sastrawi ("bukan", "tak", "jangan"). Negasi kalimat-kalimat itu tetap utuh di K1, jadi kalau ikut dihitung, efek H3 jadi tercampur. Dengan `neg_sastrawi` ada 597 kalimat bernegasi dan 1.149 tanpa negasi. Hasil dengan `neg_lengkap` (definisi proposal) dilaporkan sebagai pembanding.
4. **Bentuk negasi tidak baku bukan masalah.** "gak" dan "tdk" tidak muncul sama sekali, "ga" 1 kali, "enggak" 74 kali. Semuanya tidak ada di daftar stopword Sastrawi, jadi tidak pernah dihapus.
5. **Koreksi redaksi proposal.** Yang benar "58 teks muncul lebih dari sekali (67 baris duplikat)", bukan "67 teks".

Penjelasan lengkap ada di BAB IV laporan akhir.

---

## 8. Hasil pemodelan dan evaluasi

**Pemodelan.** TF-IDF + Logistic Regression dilatih terpisah untuk K0–K3. C dipilih dari `{0.01, 0.1, 1, 10, 100, 1000, 10000}` dengan 5-fold stratified CV pada data latih saja (skor macro-F1), lalu model dilatih ulang di seluruh data latih.

| | K0 | K1 | K2 | K3 |
|---|---:|---:|---:|---:|
| C terbaik | 1000 | 10 | 100 | 10000 |
| macro-F1 CV (%) | 85,38 ± 0,86 | 83,31 ± 0,53 | 85,23 ± 0,37 | 85,65 ± 1,06 |
| macro-F1 data evaluasi (%) | 81,37 | 77,68 | 81,35 | 82,18 |

B0: macro-F1 23,27%.

**Uji hipotesis** (n = 1.746, paired bootstrap 1.000×, seed 42):

| Hipotesis | Perbandingan | Selisih [CI 95%] | Keputusan | Status (Bigram) | Status (Unigram) |
|---|---|---:|---|---|---|
| H1 | K1 − K0 | −3,70 [−5,32; −2,14] | berbeda | **Didukung** | Tidak dapat disimpulkan |
| H2 | K2 − K0 / K2 − K1 | −0,02 [−1,35; +1,24] / +3,67 [+2,29; +5,14] | setara / berbeda | **Didukung** | Tidak didukung |
| H3 | DiD `neg_sastrawi` | Δ +0,19 [−3,72; +4,46] | tidak dapat disimpulkan | **Tidak dapat disimpulkan** | Tidak dapat disimpulkan |
| H4 | K3 − K0 | +0,80 [−0,76; +2,38] | tidak dapat disimpulkan | **Tidak dapat disimpulkan** | Didukung (setara) |

**Kesimpulan singkat.** Stopword removal bawaan Sastrawi menurunkan macro-F1 sebesar 3,70 poin, dan penurunan itu hilang ketika empat kata negasi disimpan. Hasil ini bergantung pada fitur bigram: dengan unigram saja, H1 dan H2 tidak lagi didukung. Pembahasan lengkap ada di BAB IV dan V laporan akhir.

---

## 9. FAQ

**Kenapa data evaluasi gabungan validasi + uji, bukan uji saja?**
Dengan 500 kalimat uji saja, setengah lebar interval bootstrap sekitar 2,4–3,1 poin, terlalu lebar untuk batas kesetaraan ±2 poin. Dengan 1.746 kalimat, angkanya turun menjadi 1,2–1,6 poin. C dipilih dengan CV di data latih, jadi data validasi memang tidak dipakai untuk tuning.

**Boleh pakai data validasi untuk memilih C?**
Tidak. C dipilih hanya dengan 5-fold CV di data latih, sesuai proposal.

**Kenapa ada 14 teks validasi yang dibuang?**
Teks itu persis sama dengan teks di data latih (kebocoran). Kolom `eval` sudah mengecualikannya.

**Saya mengubah aturan preprocessing (bagian 1–14). Apa yang harus dilakukan?**
Jalankan ulang `tubes_nlp.ipynb` dari awal (Run All), sehingga pemodelan (bagian 15–21) ikut diulang. Angka di `results/` dan laporan akhir perlu disesuaikan, karena pemodelan dan evaluasi ikut berubah.

**Notebook di GitHub tidak tampil atau terpotong.**
GitHub kadang gagal merender notebook besar. Buka lewat tombol "Open in Colab" di bagian 4, atau lewat [nbviewer](https://nbviewer.org/github/rkhplace/TUBESNLP/blob/main/notebooks/tubes_nlp.ipynb).

**Muncul `PERINGATAN: checksum ... berbeda`.**
Berkas di `data/raw/` bukan versi yang dipakai kelompok. Ambil ulang dari repo ini (`git checkout -- data/raw`).

**Kenapa ada dua penanda negasi?**
Lihat bagian 7 poin 3. `neg_sastrawi` untuk uji H3 utama, `neg_lengkap` sebagai pembanding sesuai definisi proposal.

---

Sumber data: [IndoNLU SmSA](https://github.com/IndoNLP/indonlu/tree/master/dataset/smsa_doc-sentiment-prosa) (Purwarianti & Crisdayanti, 2019; Wilie et al., 2020). Stopword dan stemmer: [PySastrawi 1.0.1](https://github.com/har07/PySastrawi).
