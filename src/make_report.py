"""Membuat dokumen Word bagian data dan preprocessing dari reports/data_stats.json.

    .venv\\Scripts\\python src\\make_report.py
"""

from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
S = json.loads((ROOT / "reports" / "data_stats.json").read_text(encoding="utf-8"))
OUT = ROOT / "docs" / "laporan" / "Laporan_DataPreprocessing_Kelompok12.docx"
LAB = {"positive": "Positif", "negative": "Negatif", "neutral": "Netral"}


def ribu(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def pct(x: float) -> str:
    return f"{x:.1f}".replace(".", ",") + "%"


doc = Document()
sec = doc.sections[0]
sec.page_height, sec.page_width = Cm(29.7), Cm(21)
for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(sec, side, Cm(2.5))

st = doc.styles["Normal"]
st.font.name = "Times New Roman"
st.font.size = Pt(12)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
st.paragraph_format.space_after = Pt(6)
st.paragraph_format.line_spacing = 1.15
for lvl, size in ((1, 14), (2, 12)):
    h = doc.styles[f"Heading {lvl}"]
    h.font.name, h.font.size, h.font.bold = "Times New Roman", Pt(size), True
    h.font.color.rgb = RGBColor(0, 0, 0)
    rf = h.element.rPr.rFonts
    for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        rf.attrib.pop(qn(attr), None)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(attr), "Times New Roman")
    h.paragraph_format.space_before = Pt(12)
    h.paragraph_format.space_after = Pt(6)

tabel_no = [0]


def para(text: str = "", bold_prefix: str | None = None, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    p.alignment = align
    if bold_prefix:
        p.add_run(bold_prefix).bold = True
    p.add_run(text)
    return p


def bullet(text: str, bold_prefix: str | None = None):
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if bold_prefix:
        p.add_run(bold_prefix).bold = True
    p.add_run(text)


def shade(cell, hex_color="D9D9D9"):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def table(caption: str, header: list[str], rows: list[list[str]], widths: list[float] | None = None,
          right_cols: tuple[int, ...] = (), size: int = 10):
    tabel_no[0] += 1
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.keep_with_next = True
    cap.paragraph_format.space_before = Pt(6)
    r = cap.add_run(f"Tabel {tabel_no[0]} ")
    r.bold = True
    r.font.size = Pt(11)
    cap.add_run(caption).font.size = Pt(11)
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]
        c.text = ""
        run = c.paragraphs[0].add_run(h)
        run.bold = True
        run.font.size = Pt(size)
        c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        shade(c)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            if i in right_cols:
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            run = p.add_run(v)
            run.font.size = Pt(size)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return t


def code(text: str):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.5)
    run = p.add_run(text)
    run.font.name = "Consolas"
    run.font.size = Pt(9.5)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")


# ---------------------------------------------------------------- Judul
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Laporan Bagian Data dan Preprocessing")
r.bold, r.font.size = True, Pt(16)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run(
    "Tugas Besar Natural Language Processing (CAK4NBB3), Kelompok 12\n"
    "Dampak Stopword Removal dan Stemming terhadap Klasifikasi Sentimen Berbahasa Indonesia: "
    "Analisis Peran Kata Negasi pada Dataset SmSA"
).italic = True
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Penanggung jawab: ").bold = True
p.add_run("Muhammad Rakha Pratama (103012300131)\n")
p.add_run("Tanggal: ").bold = True
p.add_run("13 Desember 2026")

ev = S["ukuran"]["evaluasi_gabungan"]
nl, ns = S["negasi_lengkap"]["evaluasi_gabungan"], S["negasi_sastrawi"]["evaluasi_gabungan"]
cek = S["pemeriksaan_data"]

# ---------------------------------------------------------------- 1
doc.add_heading("1. Ringkasan", level=1)
para(
    "Bagian ini menyiapkan data untuk empat kondisi eksperimen (K0–K3), membuat kamus stemming Sastrawi, "
    "dan menandai kalimat bernegasi, sesuai pembagian kerja di proposal (Tabel 12, minggu ke-2). "
    "Semua keluaran dihasilkan oleh satu notebook, notebooks/01_data_preprocessing.ipynb, sehingga anggota lain bisa "
    "mengulangnya dan mendapatkan berkas yang sama."
)
bullet(f"data/processed/smsa_k0_k3.csv: {ribu(12760)} kalimat dengan kolom teks K0–K3, label, split, "
       "penanda data evaluasi, dan dua penanda negasi.", "Data siap pakai. ")
bullet(f"kamus {ribu(S['stemming']['kata_unik_semua_split'])} kata ke bentuk dasar (data/processed/stem_dict.json).",
       "Kamus stemming. ")
bullet("reports/data_stats.json, sumber semua angka di dokumen ini.", "Statistik data. ")
bullet("Semua angka data di proposal cocok dengan hasil hitung ulang. Ada dua kalimat yang perlu diperbaiki "
       "redaksinya dan satu usulan untuk uji H3 (Bagian 9 dan 10).", "Pemeriksaan proposal. ")

# ---------------------------------------------------------------- 2
doc.add_heading("2. Sumber Data dan Lingkungan", level=1)
para("Dataset SmSA diunduh dari repositori resmi IndoNLU pada 13 Desember 2026:")
para("https://github.com/IndoNLP/indonlu/tree/master/dataset/smsa_doc-sentiment-prosa", align=WD_ALIGN_PARAGRAPH.LEFT)
para("Checksum SHA-256 ketiga berkas dicatat di bawah ini dan dicek otomatis setiap kali notebook dijalankan. "
     "Jika ada anggota yang memakai berkas berbeda, notebook akan memberi peringatan.")
table("Checksum SHA-256 berkas data",
      ["Berkas", "SHA-256"],
      [[f"{s}_preprocess.tsv", h] for s, h in S["sha256"].items()],
      widths=[4, 12], size=8)
para("Versi pustaka dikunci di requirements.txt: Sastrawi 1.0.1, pandas 3.1.2, numpy 2.5.5, "
     "scikit-learn 1.10.0, dengan Python 3.13.")

# ---------------------------------------------------------------- 3
doc.add_heading("3. Pemeriksaan Kesiapan Data", level=1)
bk = cek["baris_berhuruf_kapital"]
pk = cek["pendek_kurang_3_kata"]
tk = cek["pendek_bentuk_tidak_kata"]
table("Hasil pemeriksaan data",
      ["Pemeriksaan", "Hasil", "Tindakan"],
      [
          ["Label", f"Hanya tiga label ({', '.join(cek['label_unik'])}); {cek['label_kosong']} label kosong", "Siap dipakai"],
          ["Teks kosong", "Tidak ada", "–"],
          ["Duplikat di data latih",
           f"{cek['duplikat_train_teks']} teks berbeda muncul lebih dari sekali, total "
           f"{cek['duplikat_train_baris_ekstra']} baris kelebihan; label duplikat selalu sama",
           "Dibiarkan, mengikuti split resmi"],
          ["Teks sama di latih dan validasi", f"{cek['valid_sama_dengan_train']} teks", "Dikeluarkan dari data evaluasi"],
          ["Teks sama di latih dan uji", "Tidak ada", "–"],
          ["Huruf kapital", f"{bk['train']} baris latih, {bk['valid']} validasi, {bk['test']} uji", "Semua teks diubah ke huruf kecil"],
          ["Teks < 3 kata",
           f"{pk['train']} latih, {pk['valid']} validasi, {pk['test']} uji; berbentuk \"tidak + kata\": "
           f"{tk['train']} latih, {tk['valid']} validasi", "Dibiarkan; dipakai di analisis kesalahan"],
          ["Karakter non-ASCII", "Tidak ada", "–"],
          ["Teks kosong setelah preprocessing", "Tidak ada di K0–K3", "–"],
      ],
      widths=[4.2, 7.3, 4.5])

# ---------------------------------------------------------------- 4
doc.add_heading("4. Ukuran dan Distribusi Kelas", level=1)
rows = []
for s, nama in (("train", "Latih"), ("valid", "Validasi"), ("test", "Uji")):
    u = S["ukuran"][s]
    rows.append([nama, ribu(u["n"])] + [f"{ribu(u['kelas'][l]['n'])} ({pct(u['kelas'][l]['pct'])})" for l in LAB]
                + [f"{u['rata2_kata']:.1f}".replace(".", ",")])
rows.append(["Evaluasi gabungan", ribu(ev["n"])] + [f"{ribu(ev['kelas'][l]['n'])} ({pct(ev['kelas'][l]['pct'])})" for l in LAB] + ["–"])
table("Ukuran dan distribusi kelas SmSA", ["Split", "Jumlah", "Positif", "Negatif", "Netral", "Rata-rata kata"], rows,
      right_cols=(1, 2, 3, 4, 5))
para(f"Data evaluasi terdiri atas {ribu(S['ukuran']['valid_bersih']['n'])} kalimat validasi bersih dan 500 kalimat uji. "
     "Kolom eval di berkas keluaran bernilai True untuk ke-1.746 kalimat ini. Data latih tetap 11.000 kalimat "
     "sesuai split resmi.")

# ---------------------------------------------------------------- 5
doc.add_heading("5. Aturan Preprocessing K0–K3", level=1)
para("Setiap kondisi diterapkan langsung pada teks raw, tidak ditumpuk. Langkah awal semua kondisi sama: teks diubah ke "
     "huruf kecil lalu dipecah berdasarkan spasi, sama dengan tokenisasi TF-IDF di tahap pemodelan. Teks SmSA sudah "
     "memisahkan tanda baca dengan spasi, sehingga tanda baca menjadi token sendiri di semua kondisi.")
table("Definisi kondisi",
      ["Kode", "Aturan", "Token latih dihapus"],
      [
          ["K0", "Huruf kecil, pecah berdasarkan spasi", "0%"],
          ["K1", "K0 tanpa token yang ada di daftar stopword Sastrawi 1.0.1 (123 kata unik)",
           pct(S["stopword"]["pct_token_train_dihapus_K1"])],
          ["K2", "Seperti K1, tetapi \"tidak\", \"belum\", \"nggak\", dan \"tanpa\" tidak dihapus",
           pct(S["stopword"]["pct_token_train_dihapus_K2"])],
          ["K3", "Setiap token K0 diganti bentuk dasarnya dengan stemmer Sastrawi; token tanda baca dibiarkan", "0% (diubah)"],
      ],
      widths=[1.5, 11, 3.5])
para("Daftar stopword Sastrawi 1.0.1 sebenarnya berisi 126 entri, tetapi tiga di antaranya ganda (\"jika\", \"juga\", "
     "\"sementara\"), sehingga ada 123 kata unik. Stemmer Sastrawi membuang karakter non-alfanumerik, sehingga token "
     "seperti \".\" dan \",\" menjadi kosong, dan memecah token seperti \"07.00\" atau \"tiket.com\" menjadi dua kata. "
     "Token seperti itu dikembalikan ke bentuk aslinya, sehingga jumlah token K3 sama dengan K0 dan perbedaannya "
     "hanya pada bentuk kata.", "Catatan. ")
table("Contoh hasil preprocessing pada data evaluasi",
      ["Kondisi", "Teks"],
      [[k, S["contoh"][2][f"text_{k}"]] for k in ("K0", "K1", "K2", "K3")]
      + [["Label", LAB[S["contoh"][2]["label"]]]],
      widths=[2, 14])
para("Contoh ini menunjukkan masalah yang diuji H1 dan H2: di K1, kalimat negatif \"saya tidak suka ayam\" menjadi "
     "\"suka ayam\", sedangkan K2 tetap menyimpan \"tidak\". Kalimat evaluasi \"tidak enak\" (negatif) bahkan menjadi "
     "\"enak\" saja di K1.")

# ---------------------------------------------------------------- 6
doc.add_heading("6. Penanda Kalimat Bernegasi", level=1)
para("Berkas keluaran memuat dua penanda negasi:")
bullet("memuat setidaknya satu dari 10 kata {tidak, belum, nggak, enggak, gak, ga, bukan, tak, jangan, tanpa}. "
       "Ini definisi di Bagian 7.4 proposal.", "neg_lengkap: ")
bullet("memuat setidaknya satu dari 4 kata negasi yang ada di daftar stopword Sastrawi {tidak, belum, nggak, tanpa}. "
       "Hanya kalimat ini yang negasinya benar-benar hilang di K1.", "neg_sastrawi: ")


def neg_rows(key):
    out = []
    for s, nama in (("train", "Latih"), ("valid_bersih", "Validasi bersih"), ("test", "Uji"), ("evaluasi_gabungan", "Evaluasi gabungan")):
        d = S[key][s]
        out.append([f"{nama} ({ribu(d['n_total'])})", f"{ribu(d['bernegasi'])} ({pct(d['pct'])})"]
                   + [ribu(d["per_label"][l]) for l in LAB])
    return out


table("Kalimat bernegasi, definisi lengkap (neg_lengkap)", ["Data", "Bernegasi", "Positif", "Negatif", "Netral"],
      neg_rows("negasi_lengkap"), right_cols=(1, 2, 3, 4))
table("Kalimat bernegasi, hanya 4 kata negasi Sastrawi (neg_sastrawi)", ["Data", "Bernegasi", "Positif", "Negatif", "Netral"],
      neg_rows("negasi_sastrawi"), right_cols=(1, 2, 3, 4))
fq = S["frekuensi_negasi_train"]
urut = sorted((w for w in fq if fq[w] > 0), key=lambda w: -fq[w])
table("Frekuensi kata negasi di data latih",
      ["Kata", "Frekuensi", "Ada di stopword Sastrawi?"],
      [[w, ribu(fq[w]), "Ya" if w in S["stopword"]["negasi_di_sastrawi"] else "Tidak"] for w in urut]
      + [["gak, tdk, gk, ngga, engga", "0", "Tidak"]],
      widths=[5, 3, 5], right_cols=(1,))

# ---------------------------------------------------------------- 7
doc.add_heading("7. Kamus Stemming", level=1)
stm = S["stemming"]
para(f"Stemmer Sastrawi dijalankan sekali untuk {ribu(stm['kata_unik_semua_split'])} kata unik dari ketiga split "
     f"(data latih saja: {ribu(stm['kata_unik_train'])} kata setelah huruf kecil, {ribu(stm['kata_unik_train_sebelum_lowercase'])} "
     f"sebelum huruf kecil). Prosesnya memakan sekitar 22 menit di laptop. Hasilnya disimpan sebagai kamus, sehingga "
     f"menjalankan ulang notebook hanya butuh kurang dari 1 menit. Sebanyak {ribu(stm['kata_unik_yang_berubah'])} kata unik "
     "berubah bentuk.")
table("Contoh kata yang digabung stemmer",
      ["Bentuk dasar", "Kata asal (urut dari yang paling sering di data latih)"],
      [[k, ", ".join(v)] for k, v in stm["contoh_penggabungan"].items()],
      widths=[3, 13])
para("Kata penanda sentimen seperti \"kecewa\", \"enak\", dan \"bagus\" memang sudah berbentuk dasar, sesuai alasan H4. "
     "Namun stemmer juga menggabungkan bentuk superlatif dan imbuhan yang mungkin membawa intensitas, misalnya "
     "\"terenak\" dan \"mengecewakan\". Kata \"seenaknya\" (biasanya negatif) ikut digabung ke \"enak\". Contoh seperti ini "
     "bisa dipakai di analisis kesalahan H4.")

# ---------------------------------------------------------------- 8
doc.add_heading("8. Dampak pada Representasi", level=1)
ft = S["jumlah_fitur_tfidf"]
table("Jumlah fitur TF-IDF per kondisi (unigram + bigram, min_df = 2, dihitung di data latih)",
      ["Kondisi", "Jumlah fitur", "Selisih dari K0"],
      [[k, ribu(ft[k]), "–" if k == "K0" else f"{ft[k] - ft['K0']:+,}".replace(",", ".")] for k in ("K0", "K1", "K2", "K3")],
      widths=[3, 4, 4], right_cols=(1, 2))
para(f"Jumlah fitur berada di rentang 34.000–42.000, sama dengan perkiraan uji coba di proposal. Baseline B0 (selalu "
     f"\"positif\") pada data evaluasi mendapat accuracy {pct(S['B0_evaluasi']['accuracy'])} dan macro-F1 "
     f"{pct(S['B0_evaluasi']['macro_f1'])}, juga sama dengan proposal.")

# ---------------------------------------------------------------- 9
doc.add_heading("9. Kesesuaian dengan Proposal", level=1)
table("Angka proposal dibandingkan hasil hitung ulang",
      ["Butir", "Proposal", "Hasil", "Status"],
      [
          ["Ukuran split dan distribusi kelas", "11.000 / 1.260 / 500", "Sama", "Cocok"],
          ["Teks validasi yang ada di data latih", "14", str(cek["valid_sama_dengan_train"]), "Cocok"],
          ["Data evaluasi; kalimat bernegasi", "1.746; 706", f"{ribu(ev['n'])}; {nl['bernegasi']}", "Cocok"],
          ["Kalimat bernegasi per split dan label (Tabel 8)", "–", "Sama semua", "Cocok"],
          ["Token latih dihapus stopword removal", "23,2%", pct(S["stopword"]["pct_token_train_dihapus_K1"]), "Cocok"],
          ["Frekuensi tidak / belum / tanpa / nggak", "4.399 / 230 / 120 / 2", f"{ribu(fq['tidak'])} / {fq['belum']} / {fq['tanpa']} / {fq['nggak']}", "Cocok"],
          ["B0 accuracy / macro-F1", "53,6% / 23,3%", f"{pct(S['B0_evaluasi']['accuracy'])} / {pct(S['B0_evaluasi']['macro_f1'])}", "Cocok"],
          ["Rentang jumlah fitur TF-IDF", "34.000–42.000", f"{ribu(min(ft.values()))}–{ribu(max(ft.values()))}", "Cocok"],
          ["Duplikat di data latih", "\"67 teks muncul lebih dari sekali\"",
           f"{cek['duplikat_train_teks']} teks, {cek['duplikat_train_baris_ekstra']} baris kelebihan", "Perbaiki redaksi"],
          ["Kata unik untuk stemming", "18.091 kata, ±10 menit",
           f"{ribu(stm['kata_unik_train_sebelum_lowercase'])} sebelum huruf kecil; {ribu(stm['kata_unik_semua_split'])} untuk semua split, ±22 menit",
           "Sebutkan dasarnya"],
      ],
      widths=[5, 3.8, 4.7, 2.5], size=9)

# ---------------------------------------------------------------- 10
doc.add_heading("10. Catatan dan Rekomendasi untuk Kelompok", level=1)
para(f"Dari {ribu(nl['bernegasi'])} kalimat evaluasi yang bernegasi menurut definisi proposal, "
     f"{S['negasi_hanya_di_luar_sastrawi_eval']} kalimat hanya memuat negasi yang tidak dihapus Sastrawi "
     "(\"bukan\", \"tak\", \"jangan\", \"enggak\", dan sebagainya). Di K1, kalimat-kalimat ini tidak kehilangan negasinya, "
     "tetapi ikut dihitung sebagai kelompok bernegasi. Akibatnya efek yang diukur H3 bisa tercampur, padahal intervalnya "
     f"sudah lebar (±5,2 poin). Usul: uji H3 memakai neg_sastrawi ({ribu(ns['bernegasi'])} kalimat bernegasi, "
     f"{ribu(ns['n_total'] - ns['bernegasi'])} tanpa negasi), lalu laporkan hasil dengan neg_lengkap sebagai pembanding. "
     "Kedua penanda sudah tersedia di berkas keluaran.", "1. Kelompok kalimat untuk H3. ")
para(f"PDF CAK4NBB3 menyebut bentuk \"gak\", \"ga\", \"tdk\", dan \"enggak\" mungkin tidak tercakup di K2. Hasil hitung: "
     f"\"gak\" dan \"tdk\" tidak muncul sama sekali, \"ga\" muncul {fq['ga']} kali, \"enggak\" {fq['enggak']} kali. Keempatnya juga "
     "tidak ada di daftar stopword Sastrawi, jadi tidak dihapus di K1 maupun K2. Risiko ini sebaiknya diganti dengan "
     "catatan bahwa negasi seperti \"bukan\" dan \"tak\" tetap utuh di semua kondisi.", "2. Rencana cadangan kata negasi tidak baku. ")
para(f"Kalimat \"67 teks muncul lebih dari sekali\" sebaiknya diubah menjadi \"{cek['duplikat_train_teks']} teks muncul lebih dari "
     f"sekali ({cek['duplikat_train_baris_ekstra']} baris duplikat)\". Angka 18.091 kata unik adalah hitungan sebelum huruf kecil; "
     "setelah huruf kecil menjadi 18.090.", "3. Redaksi angka. ")
para("Stemming tidak perlu dijalankan ulang. Kamus sudah tersimpan dan notebook memakainya otomatis.", "4. Stemming. ")

# ---------------------------------------------------------------- 11
doc.add_heading("11. Serah Terima ke Pemodelan dan Evaluasi", level=1)
table("Kolom berkas data/processed/smsa_k0_k3.csv",
      ["Kolom", "Isi"],
      [
          ["id", "Nomor baris: latih 0–10.999, validasi 11.000–12.259, uji 12.260–12.759"],
          ["split", "train / valid / test (split resmi IndoNLU)"],
          ["eval", "True untuk 1.746 kalimat data evaluasi"],
          ["label", "positive / negative / neutral"],
          ["neg_lengkap", "Bernegasi menurut 10 kata (definisi proposal)"],
          ["neg_sastrawi", "Bernegasi menurut 4 kata negasi Sastrawi (usulan untuk H3)"],
          ["text_K0 … text_K3", "Teks tiap kondisi, huruf kecil, token dipisah spasi"],
      ],
      widths=[3.5, 12.5])
para("Untuk Muhammad Abdillah Hafizh (pemodelan), data cukup dibaca seperti ini. Teks sudah huruf kecil, jadi "
     "TF-IDF memakai tokenizer=str.split agar tokenisasinya sama:", align=WD_ALIGN_PARAGRAPH.LEFT)
code(
    'df = pd.read_csv("data/processed/smsa_k0_k3.csv")\n'
    'train, evaluasi = df[df.split == "train"], df[df["eval"]]\n'
    'vec = TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True,\n'
    '                      lowercase=False, tokenizer=str.split, token_pattern=None)\n'
    'X_train = vec.fit_transform(train["text_K1"])'
)
para("Untuk Fakhrizqi Azka Pratama (evaluasi), kolom split dipakai untuk melaporkan hasil validasi dan uji secara "
     "terpisah, sedangkan neg_lengkap dan neg_sastrawi dipakai untuk membagi kalimat pada uji H3.",
     align=WD_ALIGN_PARAGRAPH.LEFT)
para("Cara menjalankan ulang dari awal:", align=WD_ALIGN_PARAGRAPH.LEFT)
code("python -m venv .venv\n.venv\\Scripts\\python -m pip install -r requirements.txt\n.venv\\Scripts\\python -m nbconvert --execute --to notebook --inplace notebooks\\01_data_preprocessing.ipynb")

doc.save(OUT)
print(f"Tersimpan: {OUT}")
