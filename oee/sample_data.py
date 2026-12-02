"""Generator data produksi simulasi (deterministik untuk seed yang sama)."""
import random
from datetime import date, timedelta

import pandas as pd

from oee.validate import KOLOM_WAJIB

# nama mesin: (detik per unit ideal, rata-rata downtime menit/hari, rata-rata persen reject)
MESIN = {
    "Filling": (2.0, 55, 0.020),
    "Capping": (1.5, 40, 0.015),
    "Labeling": (1.8, 65, 0.025),
    "Packing": (3.0, 50, 0.010),
    "Palletizing": (6.0, 80, 0.005),
}
MENIT_RENCANA = 480  # satu shift 8 jam


def generate_sample_data(seed: int = 42, days: int = 30, start: date = date(2025, 1, 1)) -> pd.DataFrame:
    """Data produksi harian per mesin. Seed yang sama -> hasil yang sama persis."""
    rng = random.Random(seed)  # stdlib: urutan angka stabil lintas versi pustaka
    baris = []
    for hari in range(days):
        tanggal = (start + timedelta(days=hari)).isoformat()
        for mesin, (siklus, downtime_rata, reject_rata) in MESIN.items():
            downtime = min(MENIT_RENCANA, max(0, round(rng.gauss(downtime_rata, 20))))
            jalan = MENIT_RENCANA - downtime
            kecepatan = rng.uniform(0.75, 0.97)  # tidak pernah melebihi siklus ideal
            total = max(1, round(jalan * 60 / siklus * kecepatan))
            reject = min(total, round(total * max(0.0, rng.gauss(reject_rata, 0.008))))
            baris.append([tanggal, mesin, MENIT_RENCANA, downtime, siklus, total, reject])
    return pd.DataFrame(baris, columns=KOLOM_WAJIB)
