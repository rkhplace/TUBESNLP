"""Preprocessing SmSA untuk eksperimen B1 Kelompok 12.

Empat kondisi, masing-masing diterapkan langsung pada teks raw (tidak ditumpuk):
    K0  raw: huruf kecil saja
    K1  stopword removal dengan daftar Sastrawi bawaan (123 kata)
    K2  seperti K1, tetapi empat kata negasi Sastrawi tidak dihapus
    K3  stemming Sastrawi per token, tanpa stopword removal

Semua kondisi memakai tokenisasi berbasis spasi, sama seperti TF-IDF pada tahap
pemodelan. Teks SmSA sudah memisahkan tanda baca dengan spasi, jadi tanda baca
menjadi token sendiri dan dibiarkan di semua kondisi.
"""

from __future__ import annotations

import json
from pathlib import Path

from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory

# Daftar Sastrawi 1.0.1 berisi 126 entri dengan 3 duplikat ("jika", "juga",
# "sementara"), jadi 123 kata unik.
SASTRAWI_STOPWORDS: frozenset[str] = frozenset(StopWordRemoverFactory().get_stop_words())

# Kata negasi yang ada di daftar stopword Sastrawi: inilah yang hilang di K1
# dan disimpan kembali di K2.
NEGASI_SASTRAWI: frozenset[str] = frozenset({"tidak", "belum", "nggak", "tanpa"})

# Daftar negasi lengkap untuk menandai kalimat bernegasi (Bagian 7.4 proposal).
NEGASI_LENGKAP: frozenset[str] = frozenset(
    {"tidak", "belum", "nggak", "enggak", "gak", "ga", "bukan", "tak", "jangan", "tanpa"}
)

STOPWORDS_K2: frozenset[str] = SASTRAWI_STOPWORDS - NEGASI_SASTRAWI

assert len(SASTRAWI_STOPWORDS) == 123
assert NEGASI_SASTRAWI <= SASTRAWI_STOPWORDS

KONDISI = ("K0", "K1", "K2", "K3")


def tokenize(text: str) -> list[str]:
    """Huruf kecil lalu pecah berdasarkan spasi (langkah awal semua kondisi)."""
    return text.lower().split()


def k0(text: str) -> str:
    return " ".join(tokenize(text))


def k1(text: str) -> str:
    return " ".join(t for t in tokenize(text) if t not in SASTRAWI_STOPWORDS)


def k2(text: str) -> str:
    return " ".join(t for t in tokenize(text) if t not in STOPWORDS_K2)


class KamusStem:
    """Kamus kata -> bentuk dasar, disimpan ke JSON karena Sastrawi lambat.

    Stemmer Sastrawi membuang karakter non-alfanumerik, sehingga token tanda
    baca seperti "." menjadi string kosong, dan token seperti "07.00" atau
    "tiket.com" dipecah menjadi dua kata ("07 00"). Untuk kedua kasus itu
    bentuk aslinya dipertahankan, agar K3 hanya berbeda dari K0 pada bentuk
    kata dan jumlah tokennya tetap sama.
    """

    def __init__(self, path: Path):
        self.path = Path(path)
        self.kamus: dict[str, str] = {}
        if self.path.exists():
            mentah = json.loads(self.path.read_text(encoding="utf-8"))
            self.kamus = {k: self._rapikan(k, v) for k, v in mentah.items()}
        self._stemmer = None

    @staticmethod
    def _rapikan(token: str, hasil: str) -> str:
        return token if (not hasil or len(hasil.split()) != 1) else hasil

    def _stem(self, token: str) -> str:
        if self._stemmer is None:
            self._stemmer = StemmerFactory().create_stemmer()
        return self._rapikan(token, self._stemmer.stem(token))

    def lengkapi(self, tokens, progress_every: int = 2000) -> int:
        """Stem semua token yang belum ada di kamus. Mengembalikan jumlah token baru."""
        baru = sorted(set(tokens) - self.kamus.keys())
        for i, tok in enumerate(baru, 1):
            self.kamus[tok] = self._stem(tok)
            if progress_every and i % progress_every == 0:
                print(f"  stemming {i}/{len(baru)}", flush=True)
        if baru:
            self.simpan()
        return len(baru)

    def simpan(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps(dict(sorted(self.kamus.items())), ensure_ascii=False, indent=0),
            encoding="utf-8",
        )

    def k3(self, text: str) -> str:
        return " ".join(self.kamus[t] for t in tokenize(text))


def ada_kata(text: str, daftar: frozenset[str]) -> bool:
    return any(t in daftar for t in tokenize(text))
