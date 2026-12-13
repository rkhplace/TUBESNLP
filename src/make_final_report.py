"""Membuat draf Laporan Akhir (sampai tahap data dan preprocessing).

    .venv\\Scripts\\python src\\make_final_report.py

Semua angka dibaca dari reports/data_stats.json. Bagian yang belum dikerjakan
(pemodelan, evaluasi, kesimpulan akhir) diberi penanda kuning.
"""

from __future__ import annotations

import io
import json
import zipfile
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
S = json.loads((ROOT / "reports" / "data_stats.json").read_text(encoding="utf-8"))
OUT = ROOT / "docs" / "laporan" / "Laporan_Akhir_TubesNLP_B1_Kelompok12.docx"
PROPOSAL = ROOT / "docs" / "proposal" / "Proposal_TubesNLP_B1_Kelompok12.docx"
LAB = {"positive": "Positif", "negative": "Negatif", "neutral": "Netral"}
JUDUL = ("Dampak Stopword Removal dan Stemming terhadap Klasifikasi Sentimen Berbahasa Indonesia: "
         "Analisis Peran Kata Negasi pada Dataset SmSA")
ANGGOTA = [("Muhammad Rakha Pratama", "103012300131"), ("Muhammad Abdillah Hafizh", "103012300369"),
           ("Fakhrizqi Azka Pratama", "103012400265")]
FONT = "Times New Roman"


def ribu(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def pct(x: float) -> str:
    return f"{x:.1f}".replace(".", ",") + "%"


def dec(x: float) -> str:
    return f"{x:.1f}".replace(".", ",")


# ------------------------------------------------------------------ setup
doc = Document()
sec = doc.sections[0]
sec.page_height, sec.page_width = Cm(29.7), Cm(21)
sec.left_margin, sec.right_margin, sec.top_margin, sec.bottom_margin = Cm(3), Cm(2.5), Cm(2.5), Cm(2.5)


def set_font(style, size, bold=None):
    style.font.name = FONT
    style.font.size = Pt(size)
    style.font.color.rgb = RGBColor(0, 0, 0)
    if bold is not None:
        style.font.bold = bold
    rf = style.element.get_or_add_rPr().get_or_add_rFonts()
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        rf.attrib.pop(qn(a), None)
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(a), FONT)


normal = doc.styles["Normal"]
set_font(normal, 12)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.5
for lvl, size in ((1, 14), (2, 12), (3, 12)):
    h = doc.styles[f"Heading {lvl}"]
    set_font(h, size, bold=True)
    h.font.italic = False
    h.paragraph_format.space_before = Pt(12 if lvl > 1 else 0)
    h.paragraph_format.space_after = Pt(6 if lvl > 1 else 18)
    h.paragraph_format.line_spacing = 1.15
    h.paragraph_format.keep_with_next = True
doc.styles["Heading 1"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_font(doc.styles["List Bullet"], 12)
set_font(doc.styles["List Number"], 12)

state = {"bab": 0, "tabel": 0}


def page_break():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def bab(nomor_romawi: str | None, judul: str, nomor: int | None = None):
    if len(doc.paragraphs) > 1:
        page_break()
    if nomor is not None:
        state["bab"], state["tabel"] = nomor, 0
    teks = f"BAB {nomor_romawi}\n{judul.upper()}" if nomor_romawi else judul.upper()
    return doc.add_heading(teks, level=1)


def sub(teks: str, level: int = 2):
    return doc.add_heading(teks, level=level)


def para(teks: str = "", bold_prefix: str | None = None, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=True):
    p = doc.add_paragraph()
    p.alignment = align
    if indent:
        p.paragraph_format.first_line_indent = Cm(1)
    if bold_prefix:
        p.add_run(bold_prefix).bold = True
    p.add_run(teks)
    return p


def todo(teks: str):
    """Penanda bagian yang belum dikerjakan."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(f"[{teks}]")
    r.italic = True
    r.font.highlight_color = WD_COLOR_INDEX.YELLOW
    return p


def bullet(teks: str, bold_prefix: str | None = None, style="List Bullet"):
    p = doc.add_paragraph(style=style)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(3)
    if bold_prefix:
        p.add_run(bold_prefix).bold = True
    p.add_run(teks)


def shade(cell, fill="D9D9D9"):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    cell._tc.get_or_add_tcPr().append(shd)


def tabel(caption: str, header: list[str], rows: list[list[str]], widths: list[float] | None = None,
          kanan: tuple[int, ...] = (), size: int = 10, highlight_rows: tuple[int, ...] = ()):
    state["tabel"] += 1
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.keep_with_next = True
    cap.paragraph_format.space_before = Pt(6)
    cap.paragraph_format.space_after = Pt(3)
    cap.paragraph_format.line_spacing = 1.0
    r = cap.add_run(f"Tabel {state['bab']}.{state['tabel']} ")
    r.bold, r.font.size = True, Pt(11)
    cap.add_run(caption).font.size = Pt(11)
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]
        c.text = ""
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(h)
        run.bold, run.font.size = True, Pt(size)
        shade(c)
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_after = Pt(0)
            if i in kanan:
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            run = p.add_run(v)
            run.font.size = Pt(size)
            if ri in highlight_rows:
                run.font.highlight_color = WD_COLOR_INDEX.YELLOW
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    for ri, row in enumerate(t.rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        if ri == 0:
            trPr.append(OxmlElement("w:tblHeader"))
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(0)
    sp.paragraph_format.line_spacing = 1.0
    return f"Tabel {state['bab']}.{state['tabel']}"


def kode(teks: str):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.75)
    p.paragraph_format.line_spacing = 1.0
    r = p.add_run(teks)
    r.font.name, r.font.size = "Consolas", Pt(9.5)
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
    r._element.rPr.rFonts.set(qn("w:hAnsi"), "Consolas")


def field(paragraph, instr: str, placeholder: str = ""):
    r = paragraph.add_run()
    b = OxmlElement("w:fldChar")
    b.set(qn("w:fldCharType"), "begin")
    r._r.append(b)
    r2 = paragraph.add_run()
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = instr
    r2._r.append(it)
    r3 = paragraph.add_run()
    s = OxmlElement("w:fldChar")
    s.set(qn("w:fldCharType"), "separate")
    r3._r.append(s)
    paragraph.add_run(placeholder)
    r4 = paragraph.add_run()
    e = OxmlElement("w:fldChar")
    e.set(qn("w:fldCharType"), "end")
    r4._r.append(e)


# ------------------------------------------------------------------ data
cek = S["pemeriksaan_data"]
ev = S["ukuran"]["evaluasi_gabungan"]
nl, ns = S["negasi_lengkap"]["evaluasi_gabungan"], S["negasi_sastrawi"]["evaluasi_gabungan"]
fq = S["frekuensi_negasi_train"]
stm = S["stemming"]
ft = S["jumlah_fitur_tfidf"]
kf = S["konflik_label_train"]
rt = S["rata2_token_train"]
sw = S["stopword"]

# ------------------------------------------------------------------ cover
def center(teks, size=12, bold=False, after=6, italic=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run(teks)
    r.bold, r.italic, r.font.size = bold, italic, Pt(size)
    return p


for _ in range(3):
    center("", after=0)
center(JUDUL, 16, True, 24)
center("Laporan Akhir Tugas Besar", 12, True, 0)
center("Mata Kuliah Natural Language Processing (CAK4NBB3)", 12, True, 6)
center("Draf: diisi sampai tahap data dan preprocessing", 11, False, 24, italic=True)
center("Kelompok 12", 12, True, 0)
for nama, nim in ANGGOTA:
    center(f"{nama.upper()} ({nim})", 12, True, 0)
center("", after=18)
try:
    with zipfile.ZipFile(PROPOSAL) as z:
        logo = z.read("word/media/image1.png")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(io.BytesIO(logo), width=Cm(3.5))
except (FileNotFoundError, KeyError):
    center("[logo Telkom University]")
center("", after=18)
for baris in ("Program Studi Sarjana S1 Informatika", "Fakultas Informatika", "Universitas Telkom", "Bandung", "2026"):
    center(baris, 14, True, 0)

# ------------------------------------------------------------------ abstrak, daftar isi
bab(None, "Abstrak")
para("Stopword removal dan stemming sering dipakai begitu saja pada klasifikasi teks berbahasa Indonesia. Daftar "
     "stopword Sastrawi ikut menghapus kata negasi seperti \"tidak\", \"belum\", \"nggak\", dan \"tanpa\", sehingga "
     "polaritas kalimat bisa hilang. Penelitian ini menguji dampak stopword removal dan stemming Sastrawi terhadap "
     "macro-F1 klasifikasi sentimen pada dataset SmSA dengan TF-IDF dan Logistic Regression, serta menguji apakah "
     "penurunan akibat stopword removal disebabkan oleh terhapusnya kata negasi. Empat kondisi dibandingkan: teks "
     "raw (K0), stopword removal Sastrawi (K1), stopword removal yang menyimpan kata negasi (K2), dan stemming "
     "Sastrawi (K3). Pada tahap persiapan data, stopword removal menghapus "
     f"{pct(sw['pct_token_train_dihapus_K1'])} token data latih dan membuat {kf['K1']['teks']} teks menjadi "
     "identik walaupun labelnya berlawanan, misalnya \"bagus\" (positif) dan \"tidak bagus\" (negatif). Pada K2, "
     "jumlah ini turun menjadi nol.")
todo("Akan dilengkapi setelah tahap pemodelan dan evaluasi: hasil macro-F1 tiap kondisi dan keputusan H1–H4.")
p = doc.add_paragraph()
p.add_run("Kata kunci: ").bold = True
p.add_run("analisis sentimen, bahasa Indonesia, stopword removal, stemming, negasi, SmSA, TF-IDF")

bab(None, "Daftar Isi")
toc = doc.add_paragraph()
field(toc, 'TOC \\o "1-2" \\h \\z \\u', "Klik kanan lalu pilih Update Field untuk memperbarui daftar isi.")

# ------------------------------------------------------------------ BAB I
bab("I", "Pendahuluan", 1)
sub("1.1 Latar Belakang")
para("Banyak penelitian klasifikasi teks berbahasa Indonesia langsung memakai stopword removal dan stemming tanpa "
     "menguji apakah kedua langkah itu membantu. Padahal, manfaat preprocessing berbeda-beda menurut domain dan "
     "bahasa [1]. Untuk analisis sentimen, Saif dkk. [2] menemukan bahwa daftar stopword siap pakai justru "
     "menurunkan kinerja klasifikasi pada data Twitter.")
para("Kami menduga penyebabnya adalah kata negasi. Kata seperti \"tidak\" dapat membalik makna kalimat [3], tetapi "
     "daftar stopword Sastrawi [4] ikut menghapusnya. Kalimat \"kamera nya tidak bagus\" berubah menjadi \"kamera "
     "nya bagus\", sehingga model tidak lagi bisa membedakan keduanya. Pada data latih SmSA, kata \"tidak\" muncul "
     f"{ribu(fq['tidak'])} kali, dan {ribu(cek['pendek_bentuk_tidak_kata']['train'])} entri hanya berisi dua kata "
     "berbentuk \"tidak + kata\", misalnya \"tidak kecewa\" dengan label positif. Setelah stopword removal, entri "
     "itu tinggal \"kecewa\" dengan label yang tetap positif.")
para("Eksperimen ini menguji dugaan tersebut secara langsung dengan membandingkan stopword removal biasa dan versi "
     "yang tetap menyimpan kata negasi. Stemming ikut diuji sebagai pembanding, karena langkah ini mengubah bentuk "
     "kata tanpa menghapusnya.")

sub("1.2 Rumusan Masalah")
para("Pertanyaan utama penelitian ini adalah: pada klasifikasi sentimen SmSA dengan TF-IDF dan Logistic "
     "Regression, bagaimana stopword removal dan stemming memengaruhi macro-F1 dibandingkan teks tanpa "
     "preprocessing, dan apakah penurunan akibat stopword removal, jika ada, disebabkan oleh terhapusnya kata "
     "negasi? Pertanyaan ini dipecah menjadi tiga, dan ketiganya boleh terjawab \"tidak ada perbedaan\".")
bullet("Apakah stopword removal dengan daftar Sastrawi mengubah macro-F1?", "RQ1. ")
bullet("Jika macro-F1 turun, apakah penurunan itu hilang saat kata negasi tidak ikut dihapus, dan apakah "
       "penurunannya lebih besar pada kalimat yang mengandung negasi?", "RQ2. ")
bullet("Apakah stemming Sastrawi mengubah macro-F1?", "RQ3. ")

sub("1.3 Hipotesis")
para("Hipotesis dan kriteria penolakannya ditetapkan sebelum eksperimen dijalankan (Tabel 1.1).")
tabel("Hipotesis dan kriteria penolakan",
      ["Kode", "Hipotesis", "Hipotesis salah jika"],
      [
          ["H1", "Stopword removal dengan daftar Sastrawi bawaan (K1) menurunkan macro-F1 dibandingkan teks raw (K0).",
           "Interval K1 − K0 memuat nol atau positif."],
          ["H2", "Jika kata negasi tidak ikut dihapus (K2), kinerja pulih: K2 setara dengan K0 dan lebih tinggi daripada K1.",
           "K2 berbeda dari K0, atau K2 tidak lebih tinggi daripada K1."],
          ["H3", "Penurunan K1 terhadap K0 lebih besar pada kalimat bernegasi daripada kalimat tanpa negasi.",
           "Selisih penurunan antara kedua kelompok kalimat tidak berbeda dari nol."],
          ["H4", "Stemming (K3) setara dengan K0, karena kata penanda sentimen umumnya sudah berbentuk dasar.",
           "K3 berbeda dari K0."],
      ], widths=[1.4, 8.6, 5.5])

sub("1.4 Tujuan")
bullet("Mengukur pengaruh stopword removal dan stemming Sastrawi terhadap macro-F1 klasifikasi sentimen SmSA.")
bullet("Memisahkan peran kata negasi dalam pengaruh stopword removal melalui kondisi K2.")
bullet("Menyediakan pipeline yang bisa diulang, dengan data, versi pustaka, dan aturan keputusan yang dicatat.")

sub("1.5 Batasan Masalah")
bullet("Dataset yang dipakai hanya SmSA dari IndoNLU dengan split resmi.")
bullet("Model yang dipakai hanya TF-IDF dan Logistic Regression. Hasil belum tentu berlaku untuk model transformer, "
       "karena tokenisasi subword-nya bisa menyamarkan efek penghapusan kata.")
bullet("Normalisasi kata tidak baku tidak diuji, karena teks SmSA sudah dinormalisasi oleh penyusunnya.")

sub("1.6 Status Pengerjaan Laporan")
para("Laporan ini masih draf. Isinya lengkap sampai tahap data dan preprocessing. Bagian yang belum dikerjakan "
     "diberi tanda kuning. Tabel 1.2 merangkum status setiap tahap.")
tabel("Status tahapan penelitian",
      ["Tahap", "Penanggung jawab", "Status"],
      [
          ["Persiapan data, pemeriksaan data, dan statistik", "Muhammad Rakha Pratama", "Selesai"],
          ["Preprocessing K0–K3 dan kamus stemming", "Muhammad Rakha Pratama", "Selesai"],
          ["Penanda kalimat bernegasi", "Muhammad Rakha Pratama", "Selesai"],
          ["Pipeline TF-IDF + LR dan pemilihan C", "Muhammad Abdillah Hafizh", "Belum"],
          ["Evaluasi, paired bootstrap, McNemar, analisis kesalahan", "Fakhrizqi Azka Pratama", "Belum"],
          ["Pembahasan, kesimpulan, dan presentasi", "Semua anggota", "Belum"],
      ], widths=[7.5, 5, 3])

# ------------------------------------------------------------------ BAB II
bab("II", "Tinjauan Pustaka", 2)
sub("2.1 Preprocessing pada Klasifikasi Teks")
para("Uysal dan Gunal [1] menunjukkan bahwa kombinasi langkah preprocessing yang terbaik bergantung pada domain dan "
     "bahasa, sehingga langkah seperti stopword removal dan stemming tidak otomatis meningkatkan kinerja. Saif dkk. [2] "
     "menemukan bahwa daftar stopword siap pakai menurunkan kinerja analisis sentimen pada data Twitter, sedangkan "
     "daftar yang disusun dari data itu sendiri lebih baik. Temuan ini menjadi dasar untuk tidak menganggap stopword "
     "removal sebagai langkah yang selalu aman.")
sub("2.2 Negasi dalam Analisis Sentimen")
para("Wiegand dkk. [3] mengulas bahwa negasi mengubah polaritas kata di sekitarnya dan merupakan salah satu sumber "
     "kesalahan utama dalam analisis sentimen. Pada model berbasis kata seperti TF-IDF, informasi negasi hanya tersedia "
     "jika kata negasi tetap ada sebagai fitur, baik sebagai unigram maupun sebagai bagian bigram seperti \"tidak bagus\".")
sub("2.3 Stopword Removal dan Stemming Sastrawi")
para(f"Sastrawi [4] adalah pustaka preprocessing bahasa Indonesia yang menyediakan daftar stopword dan stemmer. "
     f"Versi 1.0.1 berisi {sw['jumlah_sastrawi_unik']} kata stopword unik, termasuk empat kata negasi: \"tidak\", "
     "\"belum\", \"nggak\", dan \"tanpa\". Stemmer-nya memakai pendekatan confix-stripping [7], yaitu melepas "
     "awalan, akhiran, dan konfiks berdasarkan aturan morfologi bahasa Indonesia dan kamus kata dasar.")
sub("2.4 TF-IDF dan Logistic Regression")
para("TF-IDF merepresentasikan teks sebagai vektor bobot kata, dengan kata yang sering muncul dalam satu dokumen "
     "tetapi jarang di dokumen lain mendapat bobot lebih tinggi. Logistic Regression multinomial lalu mempelajari "
     "bobot linear untuk setiap kelas. Kombinasi ini sederhana, cepat dilatih dengan CPU, dan langsung terpengaruh "
     "ketika sebuah kata dihapus atau diubah, sehingga cocok untuk mengukur efek preprocessing.")
sub("2.5 Uji Signifikansi Perbandingan Model")
para("Selisih kinerja dua sistem pada data uji yang sama perlu diuji agar tidak tertukar dengan variasi kebetulan. "
     "Berg-Kirkpatrick dkk. [5] menyarankan paired bootstrap untuk metrik NLP, sedangkan Dietterich [6] membahas uji "
     "McNemar untuk membandingkan dua pengklasifikasi pada data yang sama.")
sub("2.6 Dataset SmSA")
para("SmSA [9] adalah dataset analisis sentimen tingkat dokumen berbahasa Indonesia yang menjadi bagian dari "
     "benchmark IndoNLU [10]. Isinya ulasan dan komentar dengan label positif, negatif, atau netral.")

# ------------------------------------------------------------------ BAB III
bab("III", "Metodologi", 3)
sub("3.1 Alur Penelitian")
para("Penelitian dijalankan dalam lima tahap berurutan (Tabel 3.1). Setiap tahap menghasilkan berkas yang dipakai "
     "tahap berikutnya, sehingga seluruh alur bisa diulang dari data mentah.")
tabel("Tahapan penelitian",
      ["No.", "Tahap", "Keluaran"],
      [
          ["1", "Persiapan dan pemeriksaan data", "Data mentah terverifikasi, statistik data"],
          ["2", "Preprocessing K0–K3 dan penanda negasi", "smsa_k0_k3.csv, kamus stemming"],
          ["3", "Pemodelan TF-IDF + LR, pemilihan C dengan 5-fold CV", "Model akhir tiap kondisi, prediksi data evaluasi"],
          ["4", "Evaluasi dan uji statistik", "Macro-F1, interval bootstrap, McNemar"],
          ["5", "Analisis kesalahan dan pembahasan", "Keputusan H1–H4"],
      ], widths=[1.2, 8, 6.3])

sub("3.2 Dataset")
para("Dataset SmSA diunduh dari repositori resmi IndoNLU (berkas train_preprocess.tsv, valid_preprocess.tsv, dan "
     "test_preprocess.tsv). Checksum SHA-256 ketiga berkas dicatat (Lampiran B) dan dicek setiap kali notebook "
     "dijalankan. Data latih memakai split latih resmi. Data evaluasi adalah gabungan data validasi, tanpa "
     f"{cek['valid_sama_dengan_train']} teks yang juga ada di data latih, dan data uji, sehingga totalnya "
     f"{ribu(ev['n'])} kalimat. Penggabungan ini dipilih karena dengan 500 kalimat data uji saja, setengah lebar "
     "interval selisih antar-kondisi sekitar 2,4–3,1 poin, terlalu lebar untuk batas kesetaraan ±2 poin.")

sub("3.3 Kondisi Preprocessing")
para("Variabel bebas penelitian ini hanya satu, yaitu cara preprocessing, dengan empat level. Setiap level "
     "diterapkan langsung pada teks raw, tidak ditumpuk, sehingga K1, K2, dan K3 masing-masing hanya berbeda satu "
     "langkah dari K0. Langkah awal semua kondisi sama: teks diubah ke huruf kecil lalu dipecah berdasarkan spasi, "
     "sama dengan tokenisasi TF-IDF pada tahap pemodelan.")
tabel("Definisi kondisi eksperimen",
      ["Kode", "Kondisi", "Aturan"],
      [
          ["B0", "Kelas mayoritas", "Selalu menebak \"positif\"; batas bawah"],
          ["K0", "Raw", "Huruf kecil, pecah berdasarkan spasi; acuan semua hipotesis"],
          ["K1", "Stopword removal", f"Hapus token yang ada di daftar stopword Sastrawi 1.0.1 ({sw['jumlah_sastrawi_unik']} kata)"],
          ["K2", "Stopword removal, negasi disimpan", "Seperti K1, tetapi \"tidak\", \"belum\", \"nggak\", \"tanpa\" tidak dihapus"],
          ["K3", "Stemming", "Ganti setiap token dengan bentuk dasarnya menurut stemmer Sastrawi"],
      ], widths=[1.4, 4.6, 9.5])
para("Ada dua keputusan implementasi pada K3. Pertama, stemmer Sastrawi membuang karakter non-alfanumerik, "
     "sehingga token tanda baca seperti \".\" menjadi kosong. Kedua, stemmer memecah token seperti \"07.00\" dan "
     "\"tiket.com\" menjadi dua kata. Pada kedua kasus, token asli dipertahankan, sehingga jumlah token K3 sama "
     "persis dengan K0 dan perbedaannya hanya pada bentuk kata. Hasil stemming disimpan sebagai kamus "
     "kata-ke-bentuk-dasar, karena stemmer Sastrawi lambat.")

sub("3.4 Penanda Kalimat Bernegasi")
para("Setiap kalimat diberi dua penanda negasi. Penanda neg_lengkap bernilai benar jika kalimat memuat setidaknya "
     "satu dari sepuluh kata {tidak, belum, nggak, enggak, gak, ga, bukan, tak, jangan, tanpa}, sesuai definisi "
     "di proposal. Penanda neg_sastrawi hanya memakai empat kata negasi yang ada di daftar stopword Sastrawi. "
     "Hanya kalimat dengan neg_sastrawi yang benar-benar kehilangan kata negasinya di K1, sehingga penanda ini "
     "diusulkan sebagai pembagi utama untuk H3 (lihat Subbab 4.5).")

sub("3.5 Variabel Kontrol")
tabel("Variabel kontrol",
      ["Komponen", "Pengaturan"],
      [
          ["Langkah awal", "Semua teks diubah ke huruf kecil sebelum langkah lain"],
          ["Representasi", "TF-IDF unigram dan bigram, min_df = 2, sublinear_tf = True, tokenisasi berbasis spasi, tanpa batas jumlah fitur"],
          ["Model", "Logistic Regression multinomial, solver lbfgs, max_iter = 1.000, tanpa pembobotan kelas"],
          ["Pemilihan C", "C ∈ {0,01; 0,1; 1; 10; 100; 1.000; 10.000}, 5-fold stratified CV pada data latih, berdasarkan macro-F1"],
          ["Data latih", "Split latih resmi IndoNLU (11.000 kalimat)"],
          ["Data evaluasi", f"Validasi bersih ({ribu(S['ukuran']['valid_bersih']['n'])}) + uji (500) = {ribu(ev['n'])} kalimat"],
          ["Random seed", "42 untuk pembagian fold, model, dan bootstrap"],
          ["Lingkungan", "Python 3.13; Sastrawi 1.0.1, pandas 3.1.2, numpy 2.5.5, scikit-learn 1.10.0 (requirements.txt)"],
      ], widths=[3.5, 12])

sub("3.6 Metrik dan Aturan Keputusan")
para("Metrik utama adalah macro-F1, karena kelas netral hanya 10,4% dari data latih dan komposisi kelas data uji "
     "berbeda dari data latih. Accuracy dan F1 per kelas dilaporkan sebagai pendamping. Selisih macro-F1 antar-kondisi "
     "diuji dengan paired bootstrap 1.000 kali [5], dengan uji McNemar [6] sebagai pemeriksaan tambahan. Aturan "
     "keputusannya:")
bullet("jika interval kepercayaan 95% selisih tidak memuat nol;", "berbeda, ")
bullet("jika seluruh interval berada di antara −2 dan +2 poin macro-F1;", "setara, ")
bullet("jika interval memuat nol tetapi melewati batas ±2 poin.", "tidak dapat disimpulkan, ")

# ------------------------------------------------------------------ BAB IV
bab("IV", "Hasil dan Pembahasan", 4)
sub("4.1 Hasil Pemeriksaan Data")
bk, pk, tk = cek["baris_berhuruf_kapital"], cek["pendek_kurang_3_kata"], cek["pendek_bentuk_tidak_kata"]
para("Sebelum preprocessing, kebersihan data dan kemungkinan kebocoran antar-split diperiksa. Hasilnya ada di "
     "Tabel 4.1. Satu-satunya kebocoran adalah 14 teks validasi yang juga ada di data latih, dan teks itu "
     "dikeluarkan dari data evaluasi.")
tabel("Hasil pemeriksaan data",
      ["Pemeriksaan", "Hasil", "Tindakan"],
      [
          ["Label", "Hanya tiga label; tidak ada label kosong", "Siap dipakai"],
          ["Teks kosong", "Tidak ada", "–"],
          ["Duplikat di data latih", f"{cek['duplikat_train_teks']} teks muncul lebih dari sekali "
           f"({cek['duplikat_train_baris_ekstra']} baris duplikat); labelnya selalu sama", "Dibiarkan, mengikuti split resmi"],
          ["Teks sama di latih dan validasi", f"{cek['valid_sama_dengan_train']} teks", "Dikeluarkan dari data evaluasi"],
          ["Teks sama di latih dan uji", "Tidak ada", "–"],
          ["Huruf kapital", f"{bk['train']} baris latih, {bk['valid']} validasi", "Diubah ke huruf kecil"],
          ["Teks < 3 kata", f"{pk['train']} latih, {pk['valid']} validasi, {pk['test']} uji; "
           f"{tk['train']} entri latih berbentuk \"tidak + kata\"", "Dibiarkan; dipakai di analisis kesalahan"],
          ["Karakter non-ASCII", "Tidak ada", "–"],
          ["Singkatan tidak baku (yg, tdk, dgn, gk, bgt, krn)", "Tidak muncul di data latih", "Normalisasi tidak diperlukan"],
      ], widths=[4.3, 6.9, 4.3])

sub("4.2 Ukuran dan Distribusi Kelas")
rows = []
for s, nama in (("train", "Latih"), ("valid", "Validasi"), ("test", "Uji")):
    u = S["ukuran"][s]
    rows.append([nama, ribu(u["n"])] + [f"{ribu(u['kelas'][l]['n'])} ({pct(u['kelas'][l]['pct'])})" for l in LAB]
                + [dec(u["rata2_kata"])])
rows.append(["Evaluasi gabungan", ribu(ev["n"])] + [f"{ribu(ev['kelas'][l]['n'])} ({pct(ev['kelas'][l]['pct'])})" for l in LAB] + ["–"])
tabel("Ukuran dan distribusi kelas SmSA", ["Data", "Jumlah", "Positif", "Negatif", "Netral", "Rata-rata kata"], rows,
      kanan=(1, 2, 3, 4, 5))
para("Data latih dan validasi punya komposisi kelas yang sama. Data uji berbeda: positif dan negatif hampir "
     "seimbang, kelas netral lebih banyak, dan kalimatnya lebih pendek. Karena itu hasil pada data validasi dan data "
     "uji akan dilaporkan juga secara terpisah, di samping hasil pada data evaluasi gabungan.")

sub("4.3 Dampak Preprocessing pada Teks")
para(f"Stopword removal (K1) menghapus {pct(sw['pct_token_train_dihapus_K1'])} token data latih, dan rata-rata "
     f"panjang kalimat turun dari {dec(rt['K0'])} menjadi {dec(rt['K1'])} token. Menyimpan empat kata negasi (K2) "
     f"hanya mengurangi angka penghapusan menjadi {pct(sw['pct_token_train_dihapus_K2'])}, sehingga K1 dan K2 "
     "hampir sama kecuali pada kata negasi. Stemming (K3) tidak menghapus token, tetapi menyatukan bentuk kata, "
     "sehingga jumlah fiturnya juga berkurang (Tabel 4.3).")
tabel("Panjang kalimat dan jumlah fitur TF-IDF per kondisi (data latih)",
      ["Kondisi", "Token dihapus", "Rata-rata token", "Jumlah fitur", "Selisih fitur dari K0"],
      [
          ["K0", "0%", dec(rt["K0"]), ribu(ft["K0"]), "–"],
          ["K1", pct(sw["pct_token_train_dihapus_K1"]), dec(rt["K1"]), ribu(ft["K1"]), f"−{ribu(ft['K0'] - ft['K1'])}"],
          ["K2", pct(sw["pct_token_train_dihapus_K2"]), dec(rt["K2"]), ribu(ft["K2"]), f"−{ribu(ft['K0'] - ft['K2'])}"],
          ["K3", "0% (bentuk diubah)", dec(rt["K3"]), ribu(ft["K3"]), f"−{ribu(ft['K0'] - ft['K3'])}"],
      ], kanan=(2, 3, 4))
c = S["contoh"][2]
tabel("Contoh hasil preprocessing pada data evaluasi (label: negatif)",
      ["Kondisi", "Teks"],
      [[k, c[f"text_{k}"]] for k in ("K0", "K1", "K2", "K3")], widths=[2, 13.5])
para("Contoh di Tabel 4.4 memperlihatkan masalah yang diuji H1 dan H2. Di K1, kalimat negatif \"saya tidak suka "
     "ayam\" menjadi \"suka ayam\", sedangkan di K2 kata \"tidak\" tetap ada.")

sub("4.4 Teks yang Kehilangan Pembeda Label")
para("Untuk melihat seberapa sering stopword removal menghilangkan pembeda antar-label, dihitung jumlah teks data "
     "latih yang menjadi identik setelah preprocessing tetapi berasal dari kalimat dengan label berbeda. Pada teks "
     "seperti ini, model tidak punya informasi apa pun untuk memisahkan labelnya.")
tabel("Teks identik dengan label berbeda di data latih",
      ["Kondisi", "Teks bentrok", "Baris terlibat"],
      [[k, ribu(kf[k]["teks"]), ribu(kf[k]["baris"])] for k in ("K0", "K1", "K2", "K3")],
      widths=[3, 4, 4], kanan=(1, 2))
tabel("Contoh teks yang bentrok setelah stopword removal (K1)",
      ["Teks K1", "Asal (K0) dan label"],
      [[x["K1"], "; ".join(f"\"{t}\" ({LAB[l].lower()})" for t, l in x["asal"])] for x in S["contoh_konflik_K1"]],
      widths=[3, 12.5])
para(f"Pada K1, {kf['K1']['teks']} teks dengan {kf['K1']['baris']} baris kehilangan pembeda labelnya. Hampir semuanya "
     "berasal dari pasangan \"kata\" dan \"tidak + kata\", misalnya \"bagus\" (positif) dan \"tidak bagus\" (negatif) "
     "yang sama-sama menjadi \"bagus\". Pada K2 jumlahnya nol, jadi seluruh bentrokan ini disebabkan oleh "
     f"terhapusnya kata negasi. Pada K3 hanya ada {kf['K3']['teks']} bentrokan (\"tidak murahan\" yang positif dan "
     "\"tidak murah\" yang negatif sama-sama menjadi \"tidak murah\").")
para("Temuan ini belum menguji H1 dan H2, karena belum ada model yang dilatih. Namun temuan ini menunjukkan "
     "mekanisme yang diduga di hipotesis benar-benar terjadi di data, dan memberi alasan untuk mengharapkan K2 lebih "
     "baik daripada K1. Besarnya pengaruh terhadap macro-F1 baru bisa diketahui setelah tahap evaluasi.")

sub("4.5 Kalimat Bernegasi dan Implikasi untuk H3")


def neg_rows(key):
    out = []
    for s, nama in (("train", "Latih"), ("valid_bersih", "Validasi bersih"), ("test", "Uji"), ("evaluasi_gabungan", "Evaluasi gabungan")):
        d = S[key][s]
        out.append([nama, ribu(d["n_total"]), f"{ribu(d['bernegasi'])} ({pct(d['pct'])})"] + [ribu(d["per_label"][l]) for l in LAB])
    return out


tabel("Kalimat bernegasi menurut definisi lengkap (neg_lengkap, 10 kata)",
      ["Data", "Total", "Bernegasi", "Positif", "Negatif", "Netral"], neg_rows("negasi_lengkap"), kanan=(1, 2, 3, 4, 5))
tabel("Kalimat bernegasi menurut kata negasi Sastrawi (neg_sastrawi, 4 kata)",
      ["Data", "Total", "Bernegasi", "Positif", "Negatif", "Netral"], neg_rows("negasi_sastrawi"), kanan=(1, 2, 3, 4, 5))
urut = sorted((w for w in fq if fq[w] > 0), key=lambda w: -fq[w])
tabel("Frekuensi kata negasi di data latih",
      ["Kata", "Frekuensi", "Dihapus di K1?"],
      [[w, ribu(fq[w]), "Ya" if w in sw["negasi_di_sastrawi"] else "Tidak"] for w in urut]
      + [["gak, tdk, gk, ngga, engga", "0", "Tidak"]],
      widths=[5, 3, 4], kanan=(1,))
para(f"Dari {ribu(nl['bernegasi'])} kalimat evaluasi yang bernegasi menurut definisi lengkap, "
     f"{S['negasi_hanya_di_luar_sastrawi_eval']} kalimat hanya memuat negasi yang tidak ada di daftar stopword "
     "Sastrawi, seperti \"bukan\", \"tak\", dan \"jangan\". Kalimat ini tidak kehilangan negasinya di K1, tetapi tetap "
     "masuk kelompok bernegasi, sehingga bisa mengencerkan efek yang diukur H3. Karena itu diusulkan agar H3 diuji "
     f"dengan neg_sastrawi ({ribu(ns['bernegasi'])} kalimat bernegasi dan {ribu(ns['n_total'] - ns['bernegasi'])} "
     "tanpa negasi), dengan neg_lengkap dilaporkan sebagai pembanding.")
para("Kalimat bernegasi juga lebih sering berlabel negatif. Perbedaan hasil antara kelompok bernegasi dan tanpa "
     "negasi bisa sebagian disebabkan oleh komposisi label, sehingga F1 per kelas perlu dilaporkan pada kedua "
     f"kelompok. Kelompok bernegasi di data evaluasi hanya berisi {ns['per_label']['neutral']} kalimat netral "
     "(neg_sastrawi), jadi F1 kelas netral di kelompok ini perlu dibaca dengan hati-hati.")

sub("4.6 Hasil Stemming")
para(f"Stemmer Sastrawi dijalankan sekali untuk {ribu(stm['kata_unik_semua_split'])} kata unik dari ketiga split, "
     f"dengan waktu sekitar 22 menit. Sebanyak {ribu(stm['kata_unik_yang_berubah'])} kata unik berubah bentuk. "
     "Contoh penggabungan ada di Tabel 4.10.")
tabel("Contoh kata yang digabung stemmer",
      ["Bentuk dasar", "Kata asal (urut dari yang paling sering di data latih)"],
      [[k, ", ".join(v)] for k, v in stm["contoh_penggabungan"].items()], widths=[3, 12.5])
para("Kata penanda sentimen seperti \"kecewa\", \"enak\", dan \"bagus\" memang sudah berbentuk dasar, sesuai alasan "
     "H4. Namun stemmer juga menyatukan bentuk yang mungkin membawa intensitas atau makna lain, misalnya \"terenak\" "
     "dan \"seenaknya\" yang sama-sama menjadi \"enak\". Jika H4 ditolak, kata-kata seperti ini menjadi titik awal "
     "analisis kesalahan.")

sub("4.7 Baseline Kelas Mayoritas")
para(f"Baseline B0 yang selalu menebak \"positif\" mendapat accuracy {pct(S['B0_evaluasi']['accuracy'])} dan macro-F1 "
     f"{pct(S['B0_evaluasi']['macro_f1'])} pada data evaluasi gabungan. Setiap kondisi K0–K3 harus jauh melampaui "
     "angka ini; jika tidak, model belum belajar dari teks.")

sub("4.8 Hasil Pemodelan")
todo("Akan dilengkapi oleh Muhammad Abdillah Hafizh: nilai C terpilih per kondisi, macro-F1 cross-validation, "
     "dan waktu pelatihan.")
tabel("Hasil pemilihan C dengan 5-fold cross-validation (data latih)",
      ["Kondisi", "C terbaik", "Macro-F1 CV", "Waktu"],
      [[k, "…", "…", "…"] for k in ("K0", "K1", "K2", "K3")], kanan=(1, 2, 3), highlight_rows=(0, 1, 2, 3))

sub("4.9 Hasil Evaluasi dan Uji Hipotesis")
todo("Akan dilengkapi oleh Fakhrizqi Azka Pratama: macro-F1, accuracy, dan F1 per kelas pada data evaluasi; "
     "interval bootstrap dan McNemar untuk setiap perbandingan; hasil pada validasi dan uji secara terpisah; "
     "analisis unigram dan analisis kesalahan.")
tabel("Kinerja setiap kondisi pada data evaluasi gabungan",
      ["Kondisi", "Macro-F1", "Accuracy", "F1 positif", "F1 negatif", "F1 netral"],
      [["B0", pct(S["B0_evaluasi"]["macro_f1"]), pct(S["B0_evaluasi"]["accuracy"]),
        pct(100 * 2 * (ev["kelas"]["positive"]["n"] / ev["n"]) / (1 + ev["kelas"]["positive"]["n"] / ev["n"])),
        "0,0%", "0,0%"]]
      + [[k, "…", "…", "…", "…", "…"] for k in ("K0", "K1", "K2", "K3")],
      kanan=(1, 2, 3, 4, 5), highlight_rows=(1, 2, 3, 4))
tabel("Keputusan hipotesis",
      ["Hipotesis", "Perbandingan", "Selisih (interval 95%)", "Keputusan"],
      [["H1", "K1 − K0", "…", "…"], ["H2", "K2 − K0; K2 − K1", "…", "…"],
       ["H3", "Penurunan K1 pada kalimat bernegasi − tanpa negasi", "…", "…"], ["H4", "K3 − K0", "…", "…"]],
      widths=[2, 6, 4, 3.5], highlight_rows=(0, 1, 2, 3))

# ------------------------------------------------------------------ BAB V
bab("V", "Kesimpulan dan Saran", 5)
sub("5.1 Kesimpulan Sementara")
para("Sampai tahap data dan preprocessing, hal-hal berikut sudah dapat disimpulkan:", indent=False)
bullet("Data SmSA bersih dan siap dipakai. Semua angka data di proposal cocok dengan hasil hitung ulang, dan satu-"
       "satunya kebocoran (14 teks validasi) sudah dikeluarkan dari data evaluasi.")
bullet(f"Stopword removal Sastrawi menghapus {pct(sw['pct_token_train_dihapus_K1'])} token data latih dan membuat "
       f"{kf['K1']['teks']} teks kehilangan pembeda labelnya. Seluruh bentrokan ini hilang pada K2, sehingga "
       "berasal dari terhapusnya kata negasi.")
bullet("Stemming Sastrawi hampir tidak menimbulkan bentrokan label, tetapi menyatukan sejumlah bentuk kata yang "
       "mungkin membawa intensitas sentimen.")
bullet(f"Uji H3 sebaiknya memakai penanda neg_sastrawi, karena {S['negasi_hanya_di_luar_sastrawi_eval']} kalimat "
       "bernegasi menurut definisi lengkap tidak kehilangan negasinya di K1.")
todo("Kesimpulan akhir untuk RQ1–RQ3 akan ditulis setelah tahap evaluasi.")
sub("5.2 Saran")
bullet("Tahap pemodelan dapat langsung memakai data/processed/smsa_k0_k3.csv dengan tokenizer=str.split agar "
       "tokenisasi sama dengan preprocessing.")
bullet("Untuk memisahkan efek hilangnya bigram, perbandingan utama perlu diulang dengan unigram saja.")
todo("Saran lanjutan, misalnya pengujian pada model transformer, akan dilengkapi setelah hasil akhir tersedia.")

# ------------------------------------------------------------------ Daftar pustaka
bab(None, "Daftar Pustaka")
REF = [
    "A. K. Uysal and S. Gunal, \"The impact of preprocessing on text classification,\" Information Processing & Management, vol. 50, no. 1, pp. 104–112, 2014.",
    "H. Saif, M. Fernandez, Y. He, and H. Alani, \"On stopwords, filtering and data sparsity for sentiment analysis of Twitter,\" in Proc. 9th Int. Conf. Language Resources and Evaluation (LREC'14), Reykjavik, Iceland, 2014, pp. 810–817.",
    "M. Wiegand, A. Balahur, B. Roth, D. Klakow, and A. Montoyo, \"A survey on the role of negation in sentiment analysis,\" in Proc. Workshop on Negation and Speculation in Natural Language Processing, Uppsala, Sweden, 2010, pp. 60–68.",
    "H. A. Robbani, \"PySastrawi: Indonesian stemmer and stopword remover,\" GitHub repository, v1.0.1. [Online]. Available: https://github.com/har07/PySastrawi",
    "T. Berg-Kirkpatrick, D. Burkett, and D. Klein, \"An empirical investigation of statistical significance in NLP,\" in Proc. EMNLP-CoNLL, Jeju Island, Korea, 2012, pp. 995–1005.",
    "T. G. Dietterich, \"Approximate statistical tests for comparing supervised classification learning algorithms,\" Neural Computation, vol. 10, no. 7, pp. 1895–1923, 1998.",
    "M. Adriani, J. Asian, B. Nazief, S. M. M. Tahaghoghi, and H. E. Williams, \"Stemming Indonesian: A confix-stripping approach,\" ACM Trans. Asian Language Information Processing, vol. 6, no. 4, pp. 1–33, 2007.",
    "N. A. Salsabila, Y. A. Winatmoko, A. A. Septiandri, and A. Jamal, \"Colloquial Indonesian lexicon,\" in Proc. Int. Conf. Asian Language Processing (IALP), 2018, pp. 226–229.",
    "A. Purwarianti and I. A. P. A. Crisdayanti, \"Improving Bi-LSTM performance for Indonesian sentiment analysis using paragraph vector,\" in Proc. 2019 Int. Conf. of Advanced Informatics: Concepts, Theory and Applications (ICAICTA), 2019, pp. 1–5.",
    "B. Wilie et al., \"IndoNLU: Benchmark and resources for evaluating Indonesian natural language understanding,\" in Proc. AACL-IJCNLP, 2020, pp. 843–857.",
]
for i, r in enumerate(REF, 1):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.left_indent = Cm(1)
    p.paragraph_format.first_line_indent = Cm(-1)
    p.paragraph_format.line_spacing = 1.15
    p.add_run(f"[{i}]\t{r}")

# ------------------------------------------------------------------ Lampiran
bab(None, "Lampiran")
state["bab"], state["tabel"] = "L", 0
sub("Lampiran A. Struktur Berkas dan Cara Menjalankan")
tabel("Berkas proyek",
      ["Berkas", "Isi"],
      [
          ["notebooks/01_data_preprocessing.ipynb", "Seluruh tahap data: cek checksum, pemeriksaan data, aturan K0–K3, stemming, penanda negasi, statistik"],
          ["src/make_final_report.py", "Membuat laporan ini dari statistik"],
          ["data/raw/", "Berkas SmSA asli dari IndoNLU"],
          ["data/processed/smsa_k0_k3.csv", f"{ribu(12760)} kalimat dengan teks K0–K3, label, split, penanda evaluasi dan negasi"],
          ["data/processed/stem_dict.json", f"Kamus stemming {ribu(stm['kata_unik_semua_split'])} kata"],
          ["reports/data_stats.json", "Semua angka statistik data"],
          ["requirements.txt", "Versi pustaka"],
          ["docs/proposal/", "Proposal tugas besar (docx dan PDF)"],
          ["docs/laporan/", "Laporan akhir dan laporan bagian data"],
          ["Repositori", "https://github.com/rkhplace/TUBESNLP"],
      ], widths=[5.5, 10])
para("Cara menjalankan ulang dari awal:", indent=False)
kode("python -m venv .venv\n.venv\\Scripts\\python -m pip install -r requirements.txt\n"
     ".venv\\Scripts\\python -m nbconvert --execute --to notebook --inplace notebooks\\01_data_preprocessing.ipynb\n.venv\\Scripts\\python src\\make_final_report.py")
para("Run pertama menjalankan stemmer untuk semua kata unik (sekitar 22 menit). Run berikutnya memakai kamus yang "
     "sudah tersimpan dan selesai dalam beberapa detik.", indent=False)
sub("Lampiran B. Checksum Data")
tabel("Checksum SHA-256 berkas SmSA", ["Berkas", "SHA-256"],
      [[f"{s}_preprocess.tsv", h] for s, h in S["sha256"].items()], widths=[4, 11.5], size=8)
sub("Lampiran C. Kolom Berkas smsa_k0_k3.csv")
tabel("Kolom berkas data hasil preprocessing", ["Kolom", "Isi"],
      [
          ["id", "Nomor baris: latih 0–10.999, validasi 11.000–12.259, uji 12.260–12.759"],
          ["split", "train / valid / test (split resmi IndoNLU)"],
          ["eval", f"True untuk {ribu(ev['n'])} kalimat data evaluasi"],
          ["label", "positive / negative / neutral"],
          ["neg_lengkap", "Bernegasi menurut 10 kata"],
          ["neg_sastrawi", "Bernegasi menurut 4 kata negasi Sastrawi"],
          ["text_K0 … text_K3", "Teks tiap kondisi, huruf kecil, token dipisah spasi"],
      ], widths=[3.5, 12])

# ------------------------------------------------------------------ nomor halaman
footer = doc.sections[0].footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
field(footer, "PAGE", "1")
doc.sections[0].different_first_page_header_footer = True

doc.save(OUT)
print(f"Tersimpan: {OUT}")
