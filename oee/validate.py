"""Validasi data masukan OEE. Semua pesan error berbahasa Indonesia."""
import pandas as pd

KOLOM_WAJIB = [
    "date", "machine", "planned_minutes", "downtime_minutes",
    "ideal_cycle_sec", "total_count", "reject_count",
]
KOLOM_ANGKA = [
    "planned_minutes", "downtime_minutes", "ideal_cycle_sec",
    "total_count", "reject_count",
]


class DataValidationError(ValueError):
    """Data masukan tidak valid."""


def _baris(mask):
    """Nomor baris (mulai dari 1) untuk pesan error, maksimal 5 ditampilkan."""
    nomor = [str(i + 1) for i, salah in enumerate(mask) if salah]
    teks = ", ".join(nomor[:5])
    return teks + (", ..." if len(nomor) > 5 else "")


def validate_data(df: pd.DataFrame) -> None:
    """Lempar DataValidationError jika data tidak valid; tidak mengubah df."""
    hilang = [k for k in KOLOM_WAJIB if k not in df.columns]
    if hilang:
        raise DataValidationError(
            f"Kolom wajib tidak ditemukan: {', '.join(hilang)}."
        )

    tanggal = pd.to_datetime(df["date"], errors="coerce", format="mixed")
    salah = tanggal.isna()
    if salah.any():
        raise DataValidationError(
            f"Kolom date berisi tanggal yang tidak valid pada baris {_baris(salah.tolist())}."
        )

    for kolom in KOLOM_ANGKA:
        seri = df[kolom]
        kosong = seri.isna()
        if kosong.any():
            raise DataValidationError(
                f"Kolom {kolom} berisi nilai kosong pada baris {_baris(kosong.tolist())}."
            )
        angka = pd.to_numeric(seri, errors="coerce")
        bukan_angka = angka.isna()
        if bukan_angka.any():
            raise DataValidationError(
                f"Kolom {kolom} berisi nilai yang bukan angka pada baris {_baris(bukan_angka.tolist())}."
            )
        negatif = angka < 0
        if negatif.any():
            raise DataValidationError(
                f"Kolom {kolom} berisi angka negatif pada baris {_baris(negatif.tolist())}."
            )

    reject = pd.to_numeric(df["reject_count"])
    total = pd.to_numeric(df["total_count"])
    lebih = reject > total
    if lebih.any():
        raise DataValidationError(
            f"reject_count lebih besar dari total_count pada baris {_baris(lebih.tolist())}."
        )

    downtime = pd.to_numeric(df["downtime_minutes"])
    planned = pd.to_numeric(df["planned_minutes"])
    lebih = downtime > planned
    if lebih.any():
        raise DataValidationError(
            f"downtime_minutes lebih besar dari planned_minutes pada baris {_baris(lebih.tolist())}."
        )
