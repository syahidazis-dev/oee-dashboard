"""Pemformat angka untuk tampilan (format Indonesia, NaN -> "–")."""
import math

TANDA_KOSONG = "–"


def _kosong(x) -> bool:
    return x is None or (isinstance(x, float) and math.isnan(x))


def format_persen(x) -> str:
    """0.7423 -> '74,2%'; NaN/None -> '–'."""
    if _kosong(x):
        return TANDA_KOSONG
    return f"{x * 100:.1f}%".replace(".", ",")


def format_selisih_poin(x, target) -> str | None:
    """Selisih x terhadap target dalam poin persentase, mis. '-10,8 poin'; NaN -> None."""
    if _kosong(x):
        return None
    return f"{(x - target) * 100:+.1f} poin".replace(".", ",")
