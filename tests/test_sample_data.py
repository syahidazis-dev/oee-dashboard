import pandas as pd

from oee.sample_data import MESIN, generate_sample_data
from oee.validate import KOLOM_WAJIB, validate_data


def test_seed_sama_menghasilkan_data_sama():
    pd.testing.assert_frame_equal(generate_sample_data(seed=7), generate_sample_data(seed=7))


def test_seed_beda_menghasilkan_data_beda():
    assert not generate_sample_data(seed=1).equals(generate_sample_data(seed=2))


def test_data_lolos_validasi():
    validate_data(generate_sample_data(seed=42))


def test_bentuk_data_5_mesin_30_hari():
    df = generate_sample_data(seed=42)
    assert list(df.columns) == KOLOM_WAJIB
    assert df["machine"].nunique() == 5 == len(MESIN)
    assert df["date"].nunique() == 30
    assert len(df) == 150


def test_nilai_masuk_akal():
    df = generate_sample_data(seed=42)
    assert (df["downtime_minutes"] <= df["planned_minutes"]).all()
    assert (df["reject_count"] <= df["total_count"]).all()
    assert (df["total_count"] > 0).all()
