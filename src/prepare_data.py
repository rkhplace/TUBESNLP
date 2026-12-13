"""Menyiapkan data SmSA untuk K0-K3 dan menghitung statistik data.

Jalankan dari folder proyek:
    .venv\\Scripts\\python src\\prepare_data.py

Keluaran:
    data/processed/smsa_k0_k3.csv   satu baris per kalimat, kolom teks K0-K3
    data/processed/stem_dict.json   kamus stemming Sastrawi (cache)
    reports/data_stats.json         semua angka yang dipakai di proposal/laporan
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

sys.path.insert(0, str(Path(__file__).resolve().parent))
import preprocessing as pp  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"
FILES = {"train": "train_preprocess.tsv", "valid": "valid_preprocess.tsv", "test": "test_preprocess.tsv"}
LABEL_ORDER = ["positive", "negative", "neutral"]

# Checksum berkas yang dipakai kelompok (diunduh 13 Des 2026 dari repo IndoNLU).
EXPECTED_SHA256 = {
    "train": "50f38ceed9b31521bf1581e126620532cc9b790712938159a2cdcf6906977a9b",
    "valid": "6ab41ddc9d58a35086f05ebd2e209c74cb03d87d4f51d6abdfba674eafbefa74",
    "test": "4e8016daa8e4e1b193f2a28a79d3a7804dd4e3f926a3ab7e8a64264f5f416a6f",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_split(split: str) -> pd.DataFrame:
    df = pd.read_csv(
        RAW / FILES[split], sep="\t", header=None, names=["text", "label"],
        quoting=3, dtype=str, keep_default_na=False,
    )
    df.insert(0, "split", split)
    return df


def distribusi(labels: pd.Series) -> dict:
    n = len(labels)
    c = labels.value_counts()
    return {lab: {"n": int(c.get(lab, 0)), "pct": round(100 * c.get(lab, 0) / n, 1)} for lab in LABEL_ORDER}


def main() -> None:
    stats: dict = {}

    # 1. Checksum
    stats["sha256"] = {s: sha256(RAW / f) for s, f in FILES.items()}
    for s, h in stats["sha256"].items():
        if h != EXPECTED_SHA256[s]:
            print(f"PERINGATAN: checksum {s} berbeda dari yang dicatat kelompok")

    df = pd.concat([load_split(s) for s in FILES], ignore_index=True)
    df.insert(0, "id", range(len(df)))
    df["text_lower"] = df["text"].str.lower()
    df["n_kata"] = df["text"].str.split().str.len()

    # 2. Pemeriksaan kesiapan data (Tabel 7)
    tr, va, te = (df[df.split == s] for s in ("train", "valid", "test"))
    dup_train = tr.groupby("text")["label"].agg(["size", "nunique"])
    dup_train = dup_train[dup_train["size"] > 1]
    train_texts = set(tr["text"])
    valid_in_train = va["text"].isin(train_texts)
    cek = {
        "label_unik": sorted(df["label"].unique().tolist()),
        "label_kosong": int((df["label"].str.strip() == "").sum()),
        "teks_kosong": int((df["text"].str.strip() == "").sum()),
        "duplikat_train_teks": int(len(dup_train)),
        "duplikat_train_baris_ekstra": int((dup_train["size"] - 1).sum()),
        "duplikat_train_label_berbeda": int((dup_train["nunique"] > 1).sum()),
        "valid_sama_dengan_train": int(valid_in_train.sum()),
        "valid_sama_dengan_train_setelah_lowercase": int(va["text_lower"].isin(set(tr["text_lower"])).sum()),
        "test_sama_dengan_train": int(te["text"].isin(train_texts).sum()),
        "baris_berhuruf_kapital": {s: int((g["text"] != g["text_lower"]).sum()) for s, g in df.groupby("split")},
        "pendek_kurang_3_kata": {s: int((g["n_kata"] < 3).sum()) for s, g in df.groupby("split")},
        "non_ascii": int(df["text"].map(lambda t: not t.isascii()).sum()),
    }
    pendek = df[df["n_kata"] < 3]
    cek["pendek_bentuk_tidak_kata"] = {
        s: int(((g["n_kata"] == 2) & g["text_lower"].str.startswith("tidak ")).sum())
        for s, g in pendek.groupby("split")
    }
    stats["pemeriksaan_data"] = cek

    # 3. Data evaluasi: valid bersih + test
    df["eval"] = (df["split"] == "test") | ((df["split"] == "valid") & ~df["text"].isin(train_texts))

    stats["ukuran"] = {
        s: {"n": int(len(g)), "rata2_kata": round(g["n_kata"].mean(), 1), "kelas": distribusi(g["label"])}
        for s, g in df.groupby("split", sort=False)
    }
    stats["ukuran"]["valid_bersih"] = {"n": int((df["eval"] & (df["split"] == "valid")).sum())}
    stats["ukuran"]["evaluasi_gabungan"] = {"n": int(df["eval"].sum()), "kelas": distribusi(df.loc[df["eval"], "label"])}

    # 4. Penanda negasi
    df["neg_lengkap"] = df["text"].map(lambda t: pp.ada_kata(t, pp.NEGASI_LENGKAP))
    df["neg_sastrawi"] = df["text"].map(lambda t: pp.ada_kata(t, pp.NEGASI_SASTRAWI))

    def tabel_negasi(mask_col: str) -> dict:
        hasil = {}
        for nama, g in [("train", df[df.split == "train"]), ("valid_bersih", df[df["eval"] & (df.split == "valid")]),
                        ("test", df[df.split == "test"]), ("evaluasi_gabungan", df[df["eval"]])]:
            neg = g[g[mask_col]]
            hasil[nama] = {
                "n_total": int(len(g)),
                "bernegasi": int(len(neg)),
                "pct": round(100 * len(neg) / len(g), 1),
                "per_label": {lab: int((neg["label"] == lab).sum()) for lab in LABEL_ORDER},
            }
        return hasil

    stats["negasi_lengkap"] = tabel_negasi("neg_lengkap")
    stats["negasi_sastrawi"] = tabel_negasi("neg_sastrawi")
    ev = df[df["eval"]]
    stats["negasi_hanya_di_luar_sastrawi_eval"] = int((ev["neg_lengkap"] & ~ev["neg_sastrawi"]).sum())

    # Frekuensi token di data latih
    tok_train = Counter(t for txt in tr["text"] for t in pp.tokenize(txt))
    n_tok = sum(tok_train.values())
    stats["frekuensi_negasi_train"] = {w: int(tok_train.get(w, 0)) for w in sorted(pp.NEGASI_LENGKAP | {"tdk", "gk", "engga", "ngga"})}
    stats["frekuensi_singkatan_train"] = {w: int(tok_train.get(w, 0)) for w in ["yg", "tdk", "dgn", "gk", "bgt", "krn"]}
    stats["stopword"] = {
        "jumlah_sastrawi_unik": len(pp.SASTRAWI_STOPWORDS),
        "negasi_di_sastrawi": sorted(pp.NEGASI_SASTRAWI),
        "negasi_lengkap_tidak_di_sastrawi": sorted(pp.NEGASI_LENGKAP - pp.SASTRAWI_STOPWORDS),
        "pct_token_train_dihapus_K1": round(100 * sum(c for t, c in tok_train.items() if t in pp.SASTRAWI_STOPWORDS) / n_tok, 1),
        "pct_token_train_dihapus_K2": round(100 * sum(c for t, c in tok_train.items() if t in pp.STOPWORDS_K2) / n_tok, 1),
    }

    # 5. Bangun K0-K3
    print("Membangun K0, K1, K2 ...", flush=True)
    df["text_K0"] = df["text"].map(pp.k0)
    df["text_K1"] = df["text"].map(pp.k1)
    df["text_K2"] = df["text"].map(pp.k2)

    print("Stemming Sastrawi (kamus disimpan, run berikutnya cepat) ...", flush=True)
    kamus = pp.KamusStem(OUT / "stem_dict.json")
    semua_token = {t for txt in df["text"] for t in pp.tokenize(txt)}
    n_baru = kamus.lengkapi(semua_token)
    df["text_K3"] = df["text"].map(kamus.k3)
    berubah = sum(1 for t in semua_token if kamus.kamus[t] != t)
    stats["stemming"] = {
        "kata_unik_semua_split": len(semua_token),
        "kata_unik_train": len(tok_train),
        "kata_unik_train_sebelum_lowercase": len({t for txt in tr["text"] for t in txt.split()}),
        "kata_baru_di_stem_run_ini": n_baru,
        "kata_unik_yang_berubah": berubah,
        "contoh_penggabungan": {},
    }
    groups: dict[str, list[str]] = {}
    for w in semua_token:
        groups.setdefault(kamus.kamus[w], []).append(w)
    for root in ["puas", "kecewa", "enak", "bagus", "jalan", "layan"]:
        if root in groups:
            stats["stemming"]["contoh_penggabungan"][root] = sorted(groups[root], key=lambda w: (-tok_train.get(w, 0), w))[:8]

    # Rata-rata token dan teks yang menjadi identik tetapi labelnya berbeda (data latih)
    trp = df[df.split == "train"]
    konflik, rata2 = {}, {}
    for k in pp.KONDISI:
        col = f"text_{k}"
        rata2[k] = round(trp[col].str.split().str.len().mean(), 1)
        nlab = trp.groupby(col)["label"].nunique()
        bentrok = nlab[nlab > 1].index
        konflik[k] = {"teks": int(len(bentrok)), "baris": int(trp[col].isin(bentrok).sum())}
    stats["rata2_token_train"] = rata2
    stats["konflik_label_train"] = konflik
    contoh_k1 = []
    for t in sorted(trp.groupby("text_K1")["label"].nunique().loc[lambda s: s > 1].index):
        asal = trp[trp["text_K1"] == t][["text_K0", "label"]].drop_duplicates()
        if len(asal) == 2 and t in ("bagus", "baik", "bahaya", "bangga", "kecewa", "puas"):
            contoh_k1.append({"K1": t, "asal": asal.values.tolist()})
    stats["contoh_konflik_K1"] = contoh_k1

    # Teks kosong setelah preprocessing
    stats["teks_kosong_setelah"] = {k: int((df[f"text_{k}"].str.strip() == "").sum()) for k in pp.KONDISI}

    # 6. Jumlah fitur TF-IDF per kondisi (setting kontrol proposal, dilatih di train)
    fitur = {}
    for k in pp.KONDISI:
        vec = TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True, lowercase=False,
                              token_pattern=None, tokenizer=str.split)
        vec.fit(df.loc[df.split == "train", f"text_{k}"])
        fitur[k] = len(vec.vocabulary_)
    stats["jumlah_fitur_tfidf"] = fitur

    # 7. Baseline B0 pada data evaluasi
    y = ev["label"]
    acc = (y == "positive").mean()
    f1_pos = 2 * acc / (1 + acc)
    stats["B0_evaluasi"] = {"accuracy": round(100 * acc, 1), "macro_f1": round(100 * f1_pos / 3, 1)}

    # 8. Contoh perubahan untuk dokumentasi
    contoh_id = df[(df["eval"]) & df["neg_sastrawi"] & (df["n_kata"] <= 14)].head(3)["id"].tolist()
    stats["contoh"] = df[df["id"].isin(contoh_id)][["id", "label", "text_K0", "text_K1", "text_K2", "text_K3"]].to_dict("records")

    # Simpan
    OUT.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)
    kolom = ["id", "split", "eval", "label", "neg_lengkap", "neg_sastrawi", "text_K0", "text_K1", "text_K2", "text_K3"]
    df[kolom].to_csv(OUT / "smsa_k0_k3.csv", index=False, encoding="utf-8")
    (REPORTS / "data_stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Selesai: {OUT / 'smsa_k0_k3.csv'} ({len(df)} baris), {REPORTS / 'data_stats.json'}")


if __name__ == "__main__":
    main()
