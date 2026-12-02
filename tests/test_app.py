"""Uji app.py tanpa browser memakai streamlit.testing.v1.AppTest."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")

CSV_VALID = (
    "date,machine,planned_minutes,downtime_minutes,ideal_cycle_sec,total_count,reject_count\n"
    "2025-01-01,Filling,480,60,2,10000,100\n"
    "2025-01-02,Filling,480,0,2,10000,0\n"
)


def app():
    return AppTest.from_file(APP, default_timeout=30)


def test_awal_menampilkan_petunjuk_tanpa_error():
    at = app().run()
    assert not at.exception
    assert any("Pakai data contoh" in i.value for i in at.info)


def test_data_contoh_menampilkan_empat_angka_dan_tabel():
    at = app().run()
    at.button[0].click().run()
    assert not at.exception
    assert [m.label for m in at.metric] == ["OEE", "Availability", "Performance", "Quality"]
    assert all(m.value.endswith("%") and "nan" not in m.value.lower() for m in at.metric)
    assert len(at.dataframe) == 2


def test_csv_tidak_valid_tampil_pesan_error_bukan_traceback():
    at = app().run()
    at.file_uploader[0].set_value(("rusak.csv", b"date,machine\n2025-01-01,A\n", "text/csv")).run()
    assert not at.exception
    assert any("Kolom wajib tidak ditemukan" in e.value for e in at.error)
    assert len(at.metric) == 0


def test_csv_valid_diterima():
    at = app().run()
    at.file_uploader[0].set_value(("data.csv", CSV_VALID.encode(), "text/csv")).run()
    assert not at.exception
    assert len(at.metric) == 4


def test_data_tanpa_waktu_terencana_tampil_strip_bukan_nan():
    csv = (
        "date,machine,planned_minutes,downtime_minutes,ideal_cycle_sec,total_count,reject_count\n"
        "2025-01-01,Filling,0,0,2,0,0\n"
    )
    at = app().run()
    at.file_uploader[0].set_value(("kosong.csv", csv.encode(), "text/csv")).run()
    assert not at.exception
    assert [m.value for m in at.metric] == ["–", "–", "–", "–"]


def test_selisih_oee_vs_target_85_dan_komponen_vs_patokan_masing_masing():
    at = app().run()
    at.button[0].click().run()
    assert not at.exception
    delta = {m.label: m.delta for m in at.metric}
    assert delta == {
        "OEE": "-10,8 poin",          # 74,2% vs target 85%
        "Availability": "-2,3 poin",  # 87,7% vs patokan 90%
        "Performance": "-8,9 poin",   # 86,1% vs patokan 95%
        "Quality": "-0,8 poin",       # 98,2% vs patokan 99%
    }


def test_kartu_beri_keterangan_target_dan_patokan_kelas_dunia():
    at = app().run()
    at.button[0].click().run()
    teks = [c.value for c in at.caption]
    assert any("Target OEE: 85%" in t for t in teks)
    for persen in ("90%", "95%", "99%"):
        assert any(f"Patokan kelas dunia: {persen}" in t for t in teks)
    assert sum("Patokan kelas dunia" in t for t in teks) == 3
