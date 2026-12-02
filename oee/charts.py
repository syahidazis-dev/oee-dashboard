"""Pembuat grafik Altair untuk dashboard (label berbahasa Indonesia)."""
import altair as alt
import pandas as pd

from oee.format import BULAN_SINGKAT, format_persen, format_tanggal_singkat
from oee.targets import TARGET_OEE

WARNA_TARGET = "#d62728"
_SUMBU_PERSEN = alt.Axis(format="%", title="OEE")
_SKALA = alt.Scale(domain=[0, 1.1])  # sedikit ruang di atas 100% agar label batang tidak terpotong


def _garis_target() -> alt.Chart:
    return alt.Chart(pd.DataFrame({"y": [TARGET_OEE]})).mark_rule(
        color=WARNA_TARGET, strokeDash=[6, 4], size=2
    ).encode(y="y:Q")


def _label_tanggal_expr() -> str:
    """Ekspresi Vega: '05 Jan'. Daftar bulan diambil dari satu sumber (oee.format)."""
    bulan = "[" + ",".join(f"'{b}'" for b in BULAN_SINGKAT) + "]"
    return f"timeFormat(datum.value, '%d') + ' ' + {bulan}[month(datum.value)]"


def grafik_tren(harian: pd.DataFrame) -> alt.LayerChart:
    """Garis OEE harian + garis target."""
    d = harian.copy()
    d["date"] = pd.to_datetime(d["date"], format="mixed")
    d["tanggal_label"] = d["date"].map(format_tanggal_singkat)
    d["oee_label"] = d["oee"].map(format_persen)
    garis = alt.Chart(d).mark_line(point=True).encode(
        x=alt.X("date:T", title="Tanggal",
                axis=alt.Axis(labelExpr=_label_tanggal_expr(), labelAngle=-45, tickCount="day")),
        y=alt.Y("oee:Q", axis=_SUMBU_PERSEN, scale=alt.Scale(domain=[0, 1])),
        tooltip=[alt.Tooltip("tanggal_label:N", title="Tanggal"),
                 alt.Tooltip("oee_label:N", title="OEE")],
    )
    return garis + _garis_target()


def grafik_per_mesin(per_mesin: pd.DataFrame) -> alt.LayerChart:
    """Batang OEE per mesin dengan nilai di atas tiap batang + garis target."""
    d = per_mesin.copy()
    d["oee_label"] = d["oee"].map(format_persen)
    urutan = d.sort_values("oee", ascending=False, na_position="last")["machine"].tolist()
    dasar = alt.Chart(d).encode(x=alt.X("machine:N", title="Mesin", sort=urutan))
    batang = dasar.mark_bar().encode(
        y=alt.Y("oee:Q", axis=_SUMBU_PERSEN, scale=_SKALA),
        color=alt.condition(alt.datum.oee >= TARGET_OEE, alt.value("#2ca02c"), alt.value("#4c78a8")),
        tooltip=[alt.Tooltip("machine:N", title="Mesin"), alt.Tooltip("oee_label:N", title="OEE")],
    )
    teks = dasar.mark_text(dy=-8, fontWeight="bold").encode(
        y=alt.Y("oee:Q", scale=_SKALA), text="oee_label:N"
    )
    return batang + teks + _garis_target()
