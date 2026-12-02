from datetime import date

import pandas as pd
import pytest

from oee.filters import daftar_mesin, filter_data, rentang_tanggal
from oee.sample_data import generate_sample_data


@pytest.fixture
def df():
    return generate_sample_data(seed=1)  # 5 mesin x 30 hari, mulai 2025-01-01


def test_rentang_tanggal(df):
    assert rentang_tanggal(df) == (date(2025, 1, 1), date(2025, 1, 30))


def test_daftar_mesin_urut_abjad_tanpa_duplikat(df):
    mesin = daftar_mesin(df)
    assert mesin == sorted(mesin)
    assert len(mesin) == 5


def test_filter_tanggal_inklusif_di_kedua_ujung(df):
    hasil = filter_data(df, date(2025, 1, 5), date(2025, 1, 7), daftar_mesin(df))
    assert len(hasil) == 3 * 5
    assert hasil["date"].min() == pd.Timestamp("2025-01-05")
    assert hasil["date"].max() == pd.Timestamp("2025-01-07")


def test_filter_mesin(df):
    hasil = filter_data(df, date(2025, 1, 1), date(2025, 1, 30), ["Filling", "Packing"])
    assert set(hasil["machine"]) == {"Filling", "Packing"}
    assert len(hasil) == 2 * 30


def test_filter_gabungan_tanggal_dan_mesin(df):
    hasil = filter_data(df, date(2025, 1, 10), date(2025, 1, 10), ["Capping"])
    assert len(hasil) == 1


def test_tanpa_mesin_terpilih_hasil_kosong_dengan_kolom_utuh(df):
    hasil = filter_data(df, date(2025, 1, 1), date(2025, 1, 30), [])
    assert hasil.empty
    assert list(hasil.columns) == list(df.columns)


def test_rentang_di_luar_data_hasil_kosong(df):
    hasil = filter_data(df, date(2026, 1, 1), date(2026, 1, 2), daftar_mesin(df))
    assert hasil.empty


def test_tanggal_awal_setelah_akhir_ditolak(df):
    with pytest.raises(ValueError, match="Tanggal awal tidak boleh setelah tanggal akhir"):
        filter_data(df, date(2025, 1, 9), date(2025, 1, 8), daftar_mesin(df))


def test_filter_tidak_mengubah_data_asli(df):
    asli = df.copy()
    filter_data(df, date(2025, 1, 5), date(2025, 1, 7), ["Filling"])
    pd.testing.assert_frame_equal(df, asli)
