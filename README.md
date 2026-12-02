# Dashboard OEE Pabrik

[![Tests](https://github.com/syahidazis-dev/oee-dashboard/actions/workflows/tests.yml/badge.svg)](https://github.com/syahidazis-dev/oee-dashboard/actions/workflows/tests.yml)

Dashboard web berbahasa Indonesia untuk menghitung dan menampilkan **OEE (Overall Equipment Effectiveness)** dari data produksi harian per mesin. Dibuat dengan Python, pandas, Streamlit, dan Altair.

**Coba demo online: https://oee-dashboard-syahid.streamlit.app**

> Aplikasi demo bisa butuh beberapa detik untuk bangun jika lama tidak dibuka, dan datanya adalah simulasi.

![Tampilan dashboard dengan data contoh](docs/dashboard.png)

> Tangkapan layar di atas memakai **data contoh hasil simulasi**, bukan data pabrik sungguhan.

## Masalah yang diselesaikan

Data produksi pabrik biasanya tersimpan sebagai tabel menit rencana, menit berhenti, dan jumlah unit. Menghitung OEE dari tabel itu gampang salah, terutama saat menggabungkan banyak hari atau banyak mesin: **rata-rata persentase tidak sama dengan persentase dari total**. Proyek ini menghitung OEE dari jumlah menit dan jumlah unit, memeriksa kelayakan data sebelum dihitung, dan menampilkan hasilnya dalam bentuk yang mudah dibandingkan dengan target.

## Fitur

- Unggah CSV sendiri, atau klik **Pakai data contoh** untuk mencoba.
- Validasi data dengan pesan error berbahasa Indonesia yang menyebut kolom dan nomor baris (tanpa traceback).
- Filter rentang tanggal dan pilihan mesin di sidebar.
- Empat kartu angka: OEE, Availability, Performance, Quality, masing-masing dengan selisih terhadap target atau patokannya.
- Grafik tren OEE harian dengan garis target 85%.
- Grafik OEE per mesin dengan nilai di atas tiap batang.
- Tabel ringkasan per mesin dan tabel data mentah.
- Nilai yang tidak bisa dihitung (misalnya tidak ada waktu terencana) tampil sebagai "–", bukan "nan" dan bukan 0%.

## Cara menjalankan

Butuh **Python 3.11 atau lebih baru**.

```bash
# 1. Clone
git clone https://github.com/syahidazis-dev/oee-dashboard.git
cd oee-dashboard

# 2. (Disarankan) buat lingkungan virtual, lalu pasang paket
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt

# 3. Jalankan dashboard (buka http://localhost:8501)
python -m streamlit run app.py

# 4. Jalankan tes
python -m pytest
```

Alasan pemilihan versi paket dicatat di [requirements.txt](requirements.txt).

## Format CSV

Satu baris = produksi satu mesin pada satu hari. Semua kolom berikut wajib ada:

| Kolom | Arti |
|---|---|
| `date` | Tanggal, mis. `2025-01-01` |
| `machine` | Nama mesin |
| `planned_minutes` | Menit produksi yang direncanakan |
| `downtime_minutes` | Menit mesin berhenti |
| `ideal_cycle_sec` | Waktu ideal untuk membuat satu unit (detik) |
| `total_count` | Jumlah unit yang dihasilkan (termasuk yang reject) |
| `reject_count` | Jumlah unit reject |

Contoh:

```csv
date,machine,planned_minutes,downtime_minutes,ideal_cycle_sec,total_count,reject_count
2025-01-01,Filling,480,60,2.0,12000,240
2025-01-01,Capping,480,45,1.5,16000,200
```

Data ditolak (dengan pesan yang menjelaskan baris bermasalah) jika: kolom kurang, ada nilai kosong atau bukan angka, ada angka negatif, tanggal tidak valid, `reject_count` lebih besar dari `total_count`, atau `downtime_minutes` lebih besar dari `planned_minutes`.

## Rumus OEE

```
Waktu jalan   = planned_minutes - downtime_minutes
Waktu ideal   = total_count x ideal_cycle_sec / 60

Availability  = Waktu jalan / planned_minutes
Performance   = Waktu ideal / Waktu jalan        (maksimal 1,0)
Quality       = (total_count - reject_count) / total_count

OEE           = Availability x Performance x Quality
```

Aturan perhitungan di aplikasi ini:

- **Agregasi memakai jumlah.** Nilai per hari, per mesin, dan total dihitung dari jumlah menit dan jumlah unit, lalu dibagi, bukan dari rata-rata persentase.
- **Performance dibatasi maksimal 1,0** pada hasil agregat.
- **Pembagian dengan nol menghasilkan NaN** (tampil "–"), supaya "tidak ada data" berbeda dari "OEE 0%". Jika ada waktu terencana tetapi mesin tidak menghasilkan apa pun, OEE tetap 0%.

### Target dan patokan

| Metrik | Pembanding di aplikasi |
|---|---|
| OEE | Target 85% |
| Availability | Patokan kelas dunia 90% |
| Performance | Patokan kelas dunia 95% |
| Quality | Patokan kelas dunia 99% |

Angka-angka ini adalah pembanding yang dipakai aplikasi, ditulis di satu tempat: [oee/targets.py](oee/targets.py). Silakan sesuaikan dengan kebijakan pabrik Anda.

## Struktur folder

```
oee-dashboard/
├── app.py                 # Aplikasi Streamlit
├── oee/
│   ├── metrics.py         # Rumus Availability, Performance, Quality, OEE
│   ├── validate.py        # Validasi data masukan (pesan error Indonesia)
│   ├── loader.py          # Membaca CSV unggahan
│   ├── filters.py         # Filter tanggal dan mesin
│   ├── charts.py          # Grafik Altair
│   ├── format.py          # Format angka dan tanggal Indonesia
│   ├── targets.py         # Target OEE dan patokan komponen
│   └── sample_data.py     # Generator data contoh (simulasi)
├── tests/                 # Tes pytest
├── docs/dashboard.png     # Screenshot
├── .github/workflows/     # Tes otomatis (GitHub Actions)
├── pytest.ini             # Konfigurasi pytest
├── requirements.txt
└── LICENSE                # Lisensi MIT
```

## Catatan tentang data contoh

Data contoh dibuat oleh program ([oee/sample_data.py](oee/sample_data.py)): 5 mesin (Filling, Capping, Labeling, Packing, Palletizing) selama 30 hari dengan angka acak. Data ini **hanya simulasi** untuk mencoba dashboard dan **bukan data pabrik nyata**. Dengan seed yang sama, hasilnya selalu sama.

## Tes

Tes otomatis (pytest) mencakup validasi data, rumus (termasuk satu contoh yang dihitung manual dan kasus pembagian nol), filter, pembuat grafik, dan aplikasi Streamlit lewat `AppTest`. Workflow GitHub Actions di `.github/workflows/tests.yml` menjalankan tes pada Python 3.11 dan Python stabil terbaru. Lencana di bagian atas menampilkan status workflow terbaru di cabang `main`.

## Rencana pengembangan

Belum dikerjakan; urutannya belum final:

- Pembagian per shift dan rincian penyebab berhenti (downtime) per kategori.
- Ekspor ringkasan ke CSV atau PDF.
- Target dan patokan yang bisa diatur dari antarmuka, bukan lewat kode.
- Penyimpanan data di database agar tidak perlu mengunggah CSV berulang.

## Lisensi

[MIT](LICENSE) © 2026 Syahid Abdul Azis
