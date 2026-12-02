"""Dashboard OEE (Streamlit). Jalankan: streamlit run app.py"""
import altair as alt
import pandas as pd
import streamlit as st

from oee.filters import daftar_mesin, filter_data, rentang_tanggal
from oee.format import TANDA_KOSONG, format_persen, format_selisih_poin
from oee.loader import baca_csv
from oee.metrics import calculate_oee
from oee.sample_data import generate_sample_data
from oee.targets import PATOKAN_KELAS_DUNIA, TARGET_OEE
from oee.validate import DataValidationError

st.set_page_config(page_title="Dashboard OEE", page_icon="🏭", layout="wide")
st.title("🏭 Dashboard OEE Pabrik")
st.caption("Overall Equipment Effectiveness = Availability × Performance × Quality")

# ---------- Sumber data ----------
with st.sidebar:
    st.header("Sumber data")
    berkas = st.file_uploader("Unggah CSV produksi", type=["csv"])
    if st.button("Pakai data contoh", width="stretch"):
        st.session_state["pakai_contoh"] = True
    st.caption(
        "Kolom wajib: date, machine, planned_minutes, downtime_minutes, "
        "ideal_cycle_sec, total_count, reject_count."
    )

if berkas is not None:
    try:
        data = baca_csv(berkas)
    except DataValidationError as e:
        st.error(f"Data tidak dapat dipakai: {e}")
        st.stop()
    st.success(f"Berhasil membaca **{berkas.name}** ({len(data)} baris).")
elif st.session_state.get("pakai_contoh"):
    data = generate_sample_data(seed=42)
    st.info("Menampilkan **data contoh** (simulasi 5 mesin selama 30 hari).")
else:
    st.info("Unggah file CSV di sidebar, atau klik **Pakai data contoh** untuk mencoba.")
    st.stop()

# ---------- Filter ----------
awal_data, akhir_data = rentang_tanggal(data)
semua_mesin = daftar_mesin(data)
with st.sidebar:
    st.header("Filter")
    rentang = st.date_input(
        "Rentang tanggal", value=(awal_data, akhir_data),
        min_value=awal_data, max_value=akhir_data,
    )
    mesin_dipilih = st.multiselect("Mesin", semua_mesin, default=semua_mesin)

if not isinstance(rentang, (tuple, list)) or len(rentang) != 2:
    st.info("Pilih tanggal akhir pada rentang tanggal di sidebar.")
    st.stop()

tersaring = filter_data(data, rentang[0], rentang[1], mesin_dipilih)
if tersaring.empty:
    st.warning("Tidak ada data pada filter ini. Ubah rentang tanggal atau pilih minimal satu mesin.")
    st.stop()

# ---------- Angka utama ----------
total = calculate_oee(tersaring).iloc[0]
st.subheader(f"Ringkasan (target OEE {TARGET_OEE:.0%})")
kolom = st.columns(4)
kartu = [
    # (label, kunci, patokan, keterangan kecil)
    ("OEE", "oee", TARGET_OEE, f"Target OEE: {TARGET_OEE:.0%}"),
    *[
        (label, kunci, PATOKAN_KELAS_DUNIA[kunci],
         f"Patokan kelas dunia: {PATOKAN_KELAS_DUNIA[kunci]:.0%}")
        for label, kunci in [("Availability", "availability"),
                             ("Performance", "performance"), ("Quality", "quality")]
    ],
]
for k, (label, kunci, patokan, keterangan) in zip(kolom, kartu):
    nilai = total[kunci]
    k.metric(label, format_persen(nilai), format_selisih_poin(nilai, patokan),
             help=f"Selisih terhadap {keterangan.lower()}. “{TANDA_KOSONG}” berarti tidak ada data.")
    k.caption(keterangan)

garis_target = alt.Chart(pd.DataFrame({"y": [TARGET_OEE]})).mark_rule(
    color="#d62728", strokeDash=[6, 4], size=2
).encode(y="y:Q")
sumbu_persen = alt.Axis(format="%", title="OEE")
skala = alt.Scale(domain=[0, 1])

# ---------- Tren harian ----------
st.subheader("Tren OEE harian")
harian = calculate_oee(tersaring, by="date")
tren = alt.Chart(harian).mark_line(point=True).encode(
    x=alt.X("date:T", title="Tanggal"),
    y=alt.Y("oee:Q", axis=sumbu_persen, scale=skala),
    tooltip=[alt.Tooltip("date:T", title="Tanggal"), alt.Tooltip("oee:Q", title="OEE", format=".1%")],
)
st.altair_chart(tren + garis_target, width="stretch")
st.caption(f"Garis merah putus-putus: target {TARGET_OEE:.0%}.")

# ---------- Per mesin ----------
st.subheader("OEE per mesin")
per_mesin = calculate_oee(tersaring, by="machine")
batang = alt.Chart(per_mesin).mark_bar().encode(
    x=alt.X("machine:N", title="Mesin", sort="-y"),
    y=alt.Y("oee:Q", axis=sumbu_persen, scale=skala),
    color=alt.condition(alt.datum.oee >= TARGET_OEE, alt.value("#2ca02c"), alt.value("#4c78a8")),
    tooltip=[alt.Tooltip("machine:N", title="Mesin"), alt.Tooltip("oee:Q", title="OEE", format=".1%")],
)
st.altair_chart(batang + garis_target, width="stretch")

# ---------- Tabel ----------
st.subheader("Tabel data")
tab_ringkas, tab_mentah = st.tabs(["Ringkasan per mesin", "Data mentah"])
with tab_ringkas:
    tampil = per_mesin[["machine", "planned_minutes", "downtime_minutes", "total_count",
                        "reject_count", "availability", "performance", "quality", "oee"]].copy()
    for c in ("availability", "performance", "quality", "oee"):
        tampil[c] = tampil[c].map(format_persen)
    tampil.columns = ["Mesin", "Menit rencana", "Menit downtime", "Total unit",
                      "Unit reject", "Availability", "Performance", "Quality", "OEE"]
    st.dataframe(tampil, hide_index=True, width="stretch")
with tab_mentah:
    mentah = tersaring.copy()
    mentah["date"] = mentah["date"].dt.date
    st.dataframe(mentah, hide_index=True, width="stretch")
