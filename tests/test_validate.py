import pandas as pd
import pytest

from oee.validate import DataValidationError, validate_data

KOLOM = [
    "date", "machine", "planned_minutes", "downtime_minutes",
    "ideal_cycle_sec", "total_count", "reject_count",
]


def data_valid():
    return pd.DataFrame(
        [["2025-01-01", "A", 480, 60, 30, 600, 30]], columns=KOLOM
    )


def test_data_valid_lolos():
    validate_data(data_valid())  # tidak boleh melempar error


def test_kolom_kurang_ditolak_dan_disebut_namanya():
    df = data_valid().drop(columns=["reject_count", "machine"])
    with pytest.raises(DataValidationError, match=r"Kolom wajib tidak ditemukan.*machine.*reject_count"):
        validate_data(df)


@pytest.mark.parametrize(
    "kolom",
    ["planned_minutes", "downtime_minutes", "ideal_cycle_sec", "total_count", "reject_count"],
)
def test_angka_negatif_ditolak(kolom):
    df = data_valid()
    df[kolom] = -1
    with pytest.raises(DataValidationError, match=rf"{kolom}.*negatif"):
        validate_data(df)


def test_reject_lebih_besar_dari_total_ditolak():
    df = data_valid()
    df["reject_count"] = 601
    with pytest.raises(DataValidationError, match=r"reject_count.*lebih besar.*total_count"):
        validate_data(df)


def test_downtime_lebih_besar_dari_planned_ditolak():
    df = data_valid()
    df["downtime_minutes"] = 481
    with pytest.raises(DataValidationError, match=r"downtime_minutes.*lebih besar.*planned_minutes"):
        validate_data(df)


def test_nilai_bukan_angka_ditolak():
    df = data_valid().astype({"total_count": object})
    df.loc[0, "total_count"] = "abc"
    with pytest.raises(DataValidationError, match=r"total_count.*bukan angka"):
        validate_data(df)


def test_nilai_kosong_ditolak():
    df = data_valid()
    df["total_count"] = df["total_count"].astype(float)
    df.loc[0, "total_count"] = float("nan")
    with pytest.raises(DataValidationError, match=r"total_count.*kosong"):
        validate_data(df)


def test_error_adalah_valueerror():
    assert issubclass(DataValidationError, ValueError)


def test_tanggal_tidak_valid_ditolak():
    df = data_valid()
    df.loc[0, "date"] = "bukan-tanggal"
    with pytest.raises(DataValidationError, match=r"date.*tanggal yang tidak valid.*baris 1"):
        validate_data(df)
