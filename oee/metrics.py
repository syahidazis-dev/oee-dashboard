"""Perhitungan Availability, Performance, Quality, dan OEE.

Semua agregasi (per hari, per mesin, total) dihitung dari JUMLAH menit dan unit,
bukan rata-rata persentase. Pembagian dengan nol menghasilkan NaN ("tidak ada data"),
berbeda dari 0.0 ("ada data, hasilnya nol").
"""
import math

import pandas as pd

from oee.validate import validate_data

_JUMLAH = [
    "planned_minutes", "downtime_minutes", "run_minutes",
    "ideal_minutes", "total_count", "reject_count", "good_count",
]


def _bagi(pembilang: pd.Series, penyebut: pd.Series) -> pd.Series:
    """Pembagian aman: hasil NaN bila penyebut 0."""
    aman = penyebut.where(penyebut != 0, 1)
    return (pembilang / aman).where(penyebut != 0, math.nan).astype(float)


def calculate_oee(df: pd.DataFrame, by: str | None = None) -> pd.DataFrame:
    """Hitung OEE. by=None -> total (1 baris); by="date" atau "machine" -> per kelompok.

    Kolom hasil: jumlah menit/unit, availability, performance, quality, oee.
    Performance dibatasi maksimal 1,0 pada tingkat agregat.
    Penyebut 0 -> NaN; OEE NaN hanya bila planned_minutes total 0.
    """
    if by not in (None, "date", "machine"):
        raise ValueError(f'Parameter by harus None, "date", atau "machine", bukan {by!r}.')
    validate_data(df)

    d = pd.DataFrame({
        "date": df["date"],
        "machine": df["machine"],
        "planned_minutes": pd.to_numeric(df["planned_minutes"]),
        "downtime_minutes": pd.to_numeric(df["downtime_minutes"]),
        "total_count": pd.to_numeric(df["total_count"]),
        "reject_count": pd.to_numeric(df["reject_count"]),
    })
    d["run_minutes"] = d["planned_minutes"] - d["downtime_minutes"]
    d["ideal_minutes"] = d["total_count"] * pd.to_numeric(df["ideal_cycle_sec"]) / 60
    d["good_count"] = d["total_count"] - d["reject_count"]

    if by is None:
        hasil = d[_JUMLAH].sum().to_frame().T
    else:
        hasil = d.groupby(by, sort=True)[_JUMLAH].sum().reset_index()

    hasil["availability"] = _bagi(hasil["run_minutes"], hasil["planned_minutes"])
    hasil["performance"] = _bagi(hasil["ideal_minutes"], hasil["run_minutes"]).clip(upper=1.0)
    hasil["quality"] = _bagi(hasil["good_count"], hasil["total_count"])
    # NaN hanya bila tidak ada waktu terencana. Jika ada waktu terencana tetapi
    # Performance/Quality tak terdefinisi (tidak ada waktu jalan / unit), OEE benar-benar 0.
    hasil["oee"] = (
        hasil["availability"]
        * hasil["performance"].fillna(0.0)
        * hasil["quality"].fillna(0.0)
    )
    return hasil.reset_index(drop=True)
