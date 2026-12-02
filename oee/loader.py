"""Membaca CSV unggahan dan memvalidasinya. Semua masalah jadi DataValidationError."""
import pandas as pd

from oee.validate import DataValidationError, validate_data


def baca_csv(sumber) -> pd.DataFrame:
    """Baca CSV dari path atau objek file, lalu validasi. Tidak pernah melempar error mentah."""
    try:
        df = pd.read_csv(sumber)
    except pd.errors.EmptyDataError:
        raise DataValidationError("File CSV kosong; tidak ada data yang bisa dibaca.") from None
    except UnicodeDecodeError:
        raise DataValidationError(
            "File tidak dapat dibaca sebagai teks CSV (pastikan berformat CSV dengan encoding UTF-8)."
        ) from None
    except pd.errors.ParserError as e:
        raise DataValidationError(f"Format CSV tidak benar: {e}") from None
    validate_data(df)
    if df.empty:
        raise DataValidationError("File CSV tidak berisi baris data, hanya judul kolom.")
    return df
