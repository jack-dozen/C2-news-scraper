# 📰 News Scraper — Kelompok C2

Aplikasi desktop berbasis Python dan PyQt5 untuk melakukan web scraping artikel berita secara otomatis. Mendukung pagination, filter tanggal, serta ekspor hasil ke format **CSV** dan **Excel (.xlsx)**.

---

## 📋 Daftar Isi

- [Deskripsi Aplikasi](#-deskripsi-aplikasi)
- [Fitur Utama](#-fitur-utama)
- [Struktur Proyek](#-struktur-proyek)
- [Persyaratan Sistem](#-persyaratan-sistem)
- [Instalasi](#-instalasi)
- [Panduan Penggunaan](#-panduan-penggunaan)
- [Preview Tampilan](#-preview-tampilan)
- [Alur Kerja Aplikasi](#-alur-kerja-aplikasi)
- [Penjelasan Modul](#-penjelasan-modul)
- [Kontribusi Tim](#-kontribusi-tim)

---

## 🧩 Deskripsi Aplikasi

**News Scraper** adalah aplikasi desktop yang memungkinkan pengguna mengumpulkan artikel berita dari berbagai situs web secara otomatis hanya dengan memasukkan URL halaman berita. Aplikasi ini dibangun menggunakan arsitektur multi-modul oleh empat anggota tim, dengan pemisahan tanggung jawab yang jelas antara antarmuka pengguna, proses scraping, threading, filtering, dan ekspor data.

Proses scraping berjalan di **background thread** sehingga antarmuka tetap responsif selama pengambilan data berlangsung. Hasilnya ditampilkan secara _real-time_ dalam tabel dan dapat disimpan ke file CSV maupun Excel.

---

## ✨ Fitur Utama

| Fitur                  | Keterangan                                                                |
| ---------------------- | ------------------------------------------------------------------------- |
| 🔗 Input URL Fleksibel | Mendukung berbagai situs berita dengan deteksi link artikel otomatis      |
| 📄 Pagination Otomatis | Menjelajahi beberapa halaman listing berita sekaligus (maks. 10 halaman)  |
| 📅 Filter Tanggal      | Menyaring artikel berdasarkan rentang tanggal yang ditentukan             |
| ⚡ Non-blocking UI     | Scraping berjalan di thread terpisah, GUI tetap responsif                 |
| 📊 Export CSV & Excel  | Simpan hasil scraping dengan format rapi dan mendukung karakter Indonesia |
| 📝 Log Real-time       | Pantau proses scraping langkah demi langkah di area log                   |
| ⏹️ Stop Kapan Saja     | Hentikan proses scraping di tengah jalan tanpa menutup aplikasi           |
| 🔢 Batas Artikel       | Tentukan jumlah maksimal artikel yang ingin diambil                       |

---

## 📁 Struktur Proyek

```
news-scraper/
│
├── gui_main.py        # Modul 2 — Antarmuka GUI utama (PyQt5)
├── worker.py          # Modul 3 — Background thread scraping (QThread)
├── scraper.py         # Modul 1 — Engine scraping (requests + BeautifulSoup)
├── filter_date.py     # Modul 4b — Filter artikel berdasarkan tanggal
├── exporter.py        # Modul 4a — Export ke CSV dan Excel
│
└── README.md
```

---

## 💻 Persyaratan Sistem

- **Python** 3.8 atau lebih baru
- **Sistem Operasi:** Windows / macOS / Linux

### Library yang Dibutuhkan

| Library          | Kegunaan                     | Wajib?                       |
| ---------------- | ---------------------------- | ---------------------------- |
| `PyQt5`          | Antarmuka GUI                | ✅ Ya                        |
| `requests`       | HTTP request ke situs berita | ✅ Ya                        |
| `beautifulsoup4` | Parsing HTML                 | ✅ Ya                        |
| `pandas`         | Export ke Excel              | ⚠️ Opsional                  |
| `openpyxl`       | Engine Excel untuk pandas    | ⚠️ Opsional (bersama pandas) |

---

## 🚀 Instalasi

**1. Clone repositori ini**

```bash
git clone https://github.com/username/news-scraper.git
cd news-scraper
```

**2. Install dependensi utama**

```bash
pip install PyQt5 requests beautifulsoup4
```

**3. Install dependensi opsional (untuk fitur Export Excel)**

```bash
pip install pandas openpyxl
```

**4. Jalankan aplikasi**

```bash
python gui_main.py
```

---

## 📖 Panduan Penggunaan

### Langkah 1 — Masukkan URL Berita

Isi kolom **"URL Berita"** dengan alamat halaman listing/kategori berita dari situs yang ingin di-scrape.

```
Contoh:
https://news.detik.com/berita
https://www.kompas.com/tag/teknologi
https://tekno.tempo.co/
```

> ⚠️ URL harus diawali dengan `http://` atau `https://`

---

### Langkah 2 — Atur Parameter Scraping

| Parameter                    | Keterangan                                  | Default |
| ---------------------------- | ------------------------------------------- | ------- |
| **Maks. Halaman Pagination** | Berapa halaman listing yang akan dijelajahi | 2       |
| **Maks. Artikel**            | Batas total artikel yang akan di-scrape     | 10      |

---

### Langkah 3 — Filter Tanggal (Opsional)

1. Centang **"Aktifkan filter tanggal"**
2. Pilih tanggal **"Dari"** dan **"Sampai"** menggunakan kalender popup
3. Hanya artikel yang tanggalnya berada dalam rentang tersebut yang akan ditampilkan

---

### Langkah 4 — Mulai Scraping

Klik tombol **▶ Mulai Scraping**. Progress bar akan menampilkan status secara real-time, dan setiap artikel yang berhasil diambil langsung muncul di tabel.

Kolom yang ditampilkan di tabel:

- **Judul** — Judul artikel
- **Tanggal** — Tanggal publikasi artikel
- **Isi (Ringkasan)** — 500 karakter pertama isi artikel
- **URL** — Tautan langsung ke artikel

---

### Langkah 5 — Export Data

Setelah scraping selesai, pilih format penyimpanan:

- **💾 Export CSV** — File `.csv` dengan encoding `utf-8-sig` (kompatibel dengan Microsoft Excel)
- **📊 Export Excel** — File `.xlsx` dengan lebar kolom otomatis dan nama sheet "Hasil Scraping"

Nama file default menggunakan timestamp: `berita_YYYYMMDD_HHMMSS.csv / .xlsx`

---

### Tombol Lainnya

| Tombol       | Fungsi                                            |
| ------------ | ------------------------------------------------- |
| ⏹ Stop       | Menghentikan proses scraping yang sedang berjalan |
| 🗑 Bersihkan | Mengosongkan tabel, log, dan data hasil scraping  |

---

## 🖥️ Preview Tampilan

> Screenshot di bawah menunjukkan tampilan antarmuka aplikasi **News Scraper**.

---

### 1. Menu Scraper

![Tampilan Utama](screenshots/01_menu_scraper.png)

---

### 2. Menu Results

![Tampilan Results](screenshots/02_menu_results.png)

---

### 3. Menu Logs

![Tampilan Logs](screenshots/03_menu_logs.png)

---

### 4. Menu Export

![Tampilan Export](screenshots/04_menu_export.png)

---

### 5. Settings

![Tampilan Settings](screenshots/05_settings.png)

---

## 🔄 Alur Kerja Aplikasi

```
Pengguna Input URL
        │
        ▼
[gui_main.py] — Validasi input, mulai ScraperWorker
        │
        ▼
[worker.py — QThread] ─── berjalan di background
        │
        ├── Tahap 1: get_article_links() → kumpulkan semua URL artikel
        │                 ↑
        │           [scraper.py]
        │
        ├── Tahap 2: scrape_article() → ambil judul, tanggal, isi setiap artikel
        │                 ↑
        │           [scraper.py]
        │
        └── Kirim result_signal → [gui_main.py]
                    │
                    ▼
          [filter_date.py] — Terapkan filter tanggal (jika aktif)
                    │
                    ▼
          Tampilkan di Tabel GUI
                    │
                    ▼
        [exporter.py] — Export ke CSV / Excel
```

---

## 📦 Penjelasan Modul

### `scraper.py` — Engine Scraping (Modul 1)

Inti dari seluruh proses scraping. Bertugas:

- **`get_article_links()`** — Menelusuri halaman listing dan mengumpulkan URL artikel valid menggunakan heuristik (deteksi tahun di URL, panjang path, filter keyword)
- **`scrape_article()`** — Mengambil konten satu artikel: judul (dari `<h1>`, OG meta, atau `<title>`), tanggal (dari meta `article:published_time`, tag `<time>`, atau class CSS), dan isi artikel (dari `<article>` atau div berclass artikel)
- Menghormati server dengan delay 1 detik antar request

### `gui_main.py` — Antarmuka GUI (Modul 2)

Membangun seluruh tampilan menggunakan PyQt5:

- Panel input URL dan opsi pagination
- Panel filter tanggal dengan `QLineEdit` dan `QCheckBox`
- Tabel hasil dengan 6 kolom
- Area log dengan auto-scroll
- Progress bar dinamis
- Menghubungkan semua sinyal dari worker ke UI

### `worker.py` — Background Thread (Modul 3)

Menjalankan scraping tanpa membekukan GUI:

- Mewarisi `QThread` dari PyQt5
- Mengirim 4 jenis sinyal: `progress_signal`, `result_signal`, `log_signal`, `finished_signal`
- Mendukung penghentian paksa via flag `_is_running`
- Delay 1.5 detik antar artikel untuk menghormati server

### `filter_date.py` — Filter Tanggal (Modul 4b)

- **`filter_by_date()`** — Mengecek apakah satu artikel masuk dalam rentang tanggal
- **`filter_list_by_date()`** — Mem-filter seluruh list artikel sekaligus
- **`_parse_date()`** — Mendukung 7 format tanggal berbeda (ISO, slash, teks bulan, dsb.)

### `exporter.py` — Export Data (Modul 4a)

- **`export_to_csv()`** — Menyimpan data ke CSV dengan encoding `utf-8-sig` agar karakter Indonesia terbaca dengan benar di Excel
- **`export_to_excel()`** — Menggunakan pandas + openpyxl dengan auto-fit lebar kolom
- Keduanya menggunakan `QFileDialog` untuk dialog simpan interaktif

---

## 👥 Kontribusi Tim

- Hadi Fachriansyah
- Muhammad Fadhil Ariffin
- Muhammad Zaky Al Askary
- Rafy Ahmad Mustawan

---

## 📝 Catatan

- Aplikasi ini digunakan untuk keperluan **pendidikan dan penelitian**. Pastikan mematuhi syarat penggunaan (_Terms of Service_) setiap situs yang di-scrape.
- Beberapa situs menggunakan JavaScript rendering sehingga mungkin tidak dapat di-scrape dengan metode requests biasa.
- Jika situs menggunakan struktur HTML yang tidak standar, hasil scraping bisa saja tidak sempurna.

---
