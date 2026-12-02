import pandas as pd
import pytest

from oee.metrics import calculate_oee
from oee.validate import DataValidationError

KOLOM = [
    "date", "machine", "planned_minutes", "downtime_minutes",
    "ideal_cycle_sec", "total_count", "reject_count",
]


def tabel(*baris):
    return pd.DataFrame(list(baris), columns=KOLOM)


# Hitungan manual, mesin A, 1 Jan:
#   waktu jalan  = 480 - 60            = 420 menit
#   Availability = 420 / 480            = 0,875
#   waktu ideal  = 600 unit * 30 dtk / 60 = 300 menit
#   Performance  = 300 / 420            = 0,714285...
#   Quality      = (600 - 30) / 600     = 0,95
#   OEE          = 0,875 * 0,714285 * 0,95 = 0,59375
A = ("2025-01-01", "A", 480, 60, 30, 600, 30)
# Mesin B, 1 Jan: jalan 480, ideal 300*60/60 = 300 menit -> P = 0,625; tanpa reject.
B = ("2025-01-01", "B", 480, 0, 60, 300, 0)


def test_contoh_manual_satu_baris():
    hasil = calculate_oee(tabel(A))
    r = hasil.iloc[0]
    assert r["availability"] == pytest.approx(0.875)
    assert r["performance"] == pytest.approx(300 / 420)
    assert r["quality"] == pytest.approx(0.95)
    assert r["oee"] == pytest.approx(0.59375)


def test_total_memakai_jumlah_bukan_rata_rata_persen():
    hasil = calculate_oee(tabel(A, B))
    assert len(hasil) == 1
    r = hasil.iloc[0]
    # jumlah: planned 960, jalan 900, ideal 600 menit, unit 900, bagus 870
    assert r["availability"] == pytest.approx(900 / 960)
    assert r["performance"] == pytest.approx(600 / 900)
    assert r["quality"] == pytest.approx(870 / 900)
    assert r["oee"] == pytest.approx((900 / 960) * (600 / 900) * (870 / 900))
    rata_rata_oee = (0.59375 + 0.625) / 2
    assert r["oee"] != pytest.approx(rata_rata_oee)


def test_agregasi_per_mesin():
    hasil = calculate_oee(tabel(A, B, ("2025-01-02", "A", 480, 0, 30, 960, 0)), by="machine")
    a = hasil.set_index("machine").loc["A"]
    # mesin A dua hari: planned 960, jalan 900, ideal 300 + 480 = 780, unit 1560, bagus 1530
    assert a["availability"] == pytest.approx(900 / 960)
    assert a["performance"] == pytest.approx(780 / 900)
    assert a["quality"] == pytest.approx(1530 / 1560)
    assert set(hasil["machine"]) == {"A", "B"}


def test_agregasi_per_hari():
    hasil = calculate_oee(tabel(A, B, ("2025-01-02", "A", 480, 0, 30, 960, 0)), by="date")
    assert list(hasil["date"]) == ["2025-01-01", "2025-01-02"]
    hari1 = hasil.iloc[0]
    assert hari1["performance"] == pytest.approx(600 / 900)
    assert hasil.iloc[1]["oee"] == pytest.approx(1.0)  # 480 menit ideal / 480 jalan, tanpa reject


def test_performance_dibatasi_maksimal_1():
    # 600 unit * 60 dtk = 600 menit ideal > 420 menit jalan -> dibatasi 1,0
    hasil = calculate_oee(tabel(("2025-01-01", "A", 480, 60, 60, 600, 0)))
    assert hasil.iloc[0]["performance"] == 1.0
    assert hasil.iloc[0]["oee"] == pytest.approx(0.875)


def test_planned_nol_semua_metrik_nan():
    # tidak ada waktu terencana = tidak ada data, bukan "OEE nol"
    hasil = calculate_oee(tabel(("2025-01-01", "A", 0, 0, 30, 0, 0)))
    r = hasil.iloc[0]
    for kolom in ("availability", "performance", "quality", "oee"):
        assert pd.isna(r[kolom]), kolom


def test_waktu_jalan_nol_performance_nan_tapi_oee_nol():
    # terencana 480 menit tapi mesin mati penuh: Availability benar-benar 0, jadi OEE 0
    hasil = calculate_oee(tabel(("2025-01-01", "A", 480, 480, 30, 0, 0)))
    r = hasil.iloc[0]
    assert r["availability"] == 0.0
    assert pd.isna(r["performance"])
    assert pd.isna(r["quality"])
    assert r["oee"] == 0.0


def test_total_unit_nol_quality_nan_tapi_oee_nol():
    # mesin jalan tapi tidak menghasilkan unit: Quality tak terdefinisi, OEE tetap 0
    hasil = calculate_oee(tabel(("2025-01-01", "A", 480, 60, 30, 0, 0)))
    r = hasil.iloc[0]
    assert r["availability"] == pytest.approx(0.875)
    assert r["performance"] == 0.0
    assert pd.isna(r["quality"])
    assert r["oee"] == 0.0


def test_kelompok_tanpa_data_nan_tidak_mengganggu_kelompok_lain():
    hasil = calculate_oee(
        tabel(A, ("2025-01-01", "C", 0, 0, 30, 0, 0)), by="machine"
    ).set_index("machine")
    assert pd.isna(hasil.loc["C", "oee"])
    assert hasil.loc["A", "oee"] == pytest.approx(0.59375)


def test_data_tidak_valid_ditolak_sebelum_dihitung():
    with pytest.raises(DataValidationError):
        calculate_oee(tabel(("2025-01-01", "A", 480, 60, 30, 100, 101)))


def test_by_tidak_dikenal_ditolak():
    with pytest.raises(ValueError, match="by"):
        calculate_oee(tabel(A), by="shift")


def test_input_tidak_diubah():
    df = tabel(A, B)
    asli = df.copy()
    calculate_oee(df, by="machine")
    pd.testing.assert_frame_equal(df, asli)
