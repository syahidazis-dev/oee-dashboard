"""Logika filter data untuk dashboard (tanpa ketergantungan pada Streamlit)."""
from datetime import date

import pandas as pd


def rentang_tanggal(df: pd.DataFrame) -> tuple[date, date]:
    """Tanggal paling awal dan paling akhir dalam data."""
    tanggal = pd.to_datetime(df["date"], format="mixed")
    return tanggal.min().date(), tanggal.max().date()


def daftar_mesin(df: pd.DataFrame) -> list[str]:
    """Nama mesin unik, urut abjad."""
    return sorted(df["machine"].astype(str).unique())


def filter_data(df: pd.DataFrame, awal: date, akhir: date, mesin: list[str]) -> pd.DataFrame:
    """Saring data pada rentang tanggal (inklusif) dan mesin terpilih.

    Hasil berupa salinan dengan kolom date bertipe datetime. Daftar mesin kosong -> hasil kosong.
    """
    if awal > akhir:
        raise ValueError("Tanggal awal tidak boleh setelah tanggal akhir.")
    hasil = df.copy()
    hasil["date"] = pd.to_datetime(hasil["date"], format="mixed")
    mask = (
        (hasil["date"] >= pd.Timestamp(awal))
        & (hasil["date"] <= pd.Timestamp(akhir))
        & hasil["machine"].astype(str).isin(mesin)
    )
    return hasil[mask].reset_index(drop=True)
