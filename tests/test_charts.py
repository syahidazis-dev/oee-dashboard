import json

import pandas as pd

from oee.charts import grafik_per_mesin, grafik_tren
from oee.metrics import calculate_oee
from oee.sample_data import generate_sample_data


def spec(chart) -> str:
    return json.dumps(chart.to_dict(), ensure_ascii=False)


def test_sumbu_tanggal_tren_memakai_format_singkat_indonesia():
    harian = calculate_oee(generate_sample_data(seed=1), by="date")
    s = spec(grafik_tren(harian))
    assert "labelExpr" in s
    assert "'Agu'" in s and "'Mei'" in s and "'Des'" in s  # nama bulan Indonesia, bukan bahasa Inggris
    assert "%d" in s  # tanggal dua digit di depan nama bulan


def test_tren_punya_garis_target_85():
    harian = calculate_oee(generate_sample_data(seed=1), by="date")
    layers = grafik_tren(harian).to_dict()["layer"]
    assert any(l["mark"]["type"] == "rule" for l in layers)
    assert "0.85" in spec(grafik_tren(harian))


def test_batang_per_mesin_punya_label_nilai_format_indonesia():
    per_mesin = pd.DataFrame({"machine": ["A", "B"], "oee": [0.7931, 0.5]})
    chart = grafik_per_mesin(per_mesin).to_dict()
    jenis = [l["mark"]["type"] for l in chart["layer"]]
    assert "bar" in jenis and "text" in jenis
    s = spec(grafik_per_mesin(per_mesin))
    assert "79,3%" in s and "50,0%" in s
    assert "79.3%" not in s  # bukan format titik desimal


def test_label_batang_nan_jadi_strip():
    per_mesin = pd.DataFrame({"machine": ["A", "C"], "oee": [0.8, float("nan")]})
    assert '"–"' in spec(grafik_per_mesin(per_mesin))
