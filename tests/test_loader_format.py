import io
import math

import pytest

from oee.format import format_persen, format_selisih_poin
from oee.loader import baca_csv
from oee.validate import DataValidationError

CSV_VALID = (
    "date,machine,planned_minutes,downtime_minutes,ideal_cycle_sec,total_count,reject_count\n"
    "2025-01-01,Filling,480,60,2,10000,100\n"
)


def test_baca_csv_valid():
    df = baca_csv(io.BytesIO(CSV_VALID.encode("utf-8")))
    assert len(df) == 1 and df.loc[0, "machine"] == "Filling"


def test_baca_csv_kolom_kurang_pesan_dari_validasi():
    csv = "date,machine\n2025-01-01,Filling\n"
    with pytest.raises(DataValidationError, match="Kolom wajib tidak ditemukan"):
        baca_csv(io.BytesIO(csv.encode()))


def test_baca_csv_kosong_pesan_indonesia():
    with pytest.raises(DataValidationError, match="File CSV kosong"):
        baca_csv(io.BytesIO(b""))


def test_baca_csv_bukan_teks_pesan_indonesia():
    with pytest.raises(DataValidationError, match="tidak dapat dibaca"):
        baca_csv(io.BytesIO(b"\xff\xfe\x00\x81\x82"))


def test_baca_csv_tanpa_baris_data_ditolak():
    header = CSV_VALID.splitlines()[0] + "\n"
    with pytest.raises(DataValidationError, match="tidak berisi baris data"):
        baca_csv(io.BytesIO(header.encode()))


def test_format_persen():
    assert format_persen(0.7423) == "74,2%"
    assert format_persen(1.0) == "100,0%"
    assert format_persen(0.0) == "0,0%"


def test_format_persen_nan_dan_none_jadi_strip():
    assert format_persen(math.nan) == "–"
    assert format_persen(None) == "–"


def test_format_selisih_poin():
    assert format_selisih_poin(0.742, 0.85) == "-10,8 poin"
    assert format_selisih_poin(0.9, 0.85) == "+5,0 poin"
    assert format_selisih_poin(math.nan, 0.85) is None


def test_format_tanggal_singkat_nama_bulan_indonesia():
    import pandas as pd
    from oee.format import format_tanggal_singkat

    assert format_tanggal_singkat(pd.Timestamp("2025-01-05")) == "05 Jan"
    assert format_tanggal_singkat(pd.Timestamp("2025-05-17")) == "17 Mei"
    assert format_tanggal_singkat(pd.Timestamp("2025-08-01")) == "01 Agu"
    assert format_tanggal_singkat(pd.Timestamp("2025-10-31")) == "31 Okt"
    assert format_tanggal_singkat(pd.Timestamp("2025-12-09")) == "09 Des"
