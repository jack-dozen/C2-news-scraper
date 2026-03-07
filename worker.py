# =============================================================
# MODUL 3 - worker.py
# Dibuat oleh: Anggota 3
# Tugas: Menjalankan scraping di background thread (QThread)
#        supaya GUI tidak freeze, dan mengirim sinyal progress
# =============================================================

import time
from PyQt5.QtCore import QThread, pyqtSignal

# Import scraper dari Modul 1
from scraper import get_article_links, scrape_article


class ScraperWorker(QThread):
    """
    Worker thread yang menjalankan proses scraping di background.

    Kenapa pakai QThread?
    -> Supaya GUI (tampilan) tidak freeze/hang waktu scraping sedang berjalan.
       Semua proses berat dijalankan di thread ini, lalu hasilnya
       dikirim ke GUI lewat signal.

    Signals:
        progress_signal  : mengirim (nilai_persen, teks) ke progress bar
        result_signal    : mengirim 1 artikel (dict) ke tabel GUI
        log_signal       : mengirim pesan teks ke log area
        finished_signal  : dikirim saat scraping selesai, isi = total artikel
    """

    # Definisi sinyal (cara berkomunikasi dari thread ke GUI)
    progress_signal  = pyqtSignal(int, str)   # (persen, teks)
    result_signal    = pyqtSignal(dict)         # satu artikel
    log_signal       = pyqtSignal(str)          # pesan log
    finished_signal  = pyqtSignal(int)          # total artikel selesai

    def __init__(self, url, max_pages=2, max_articles=10):
        """
        Parameter:
            url          : URL halaman utama / kategori berita
            max_pages    : batas pagination yang di-crawl
            max_articles : batas jumlah artikel yang di-scrape
        """
        super().__init__()
        self.url          = url
        self.max_pages    = max_pages
        self.max_articles = max_articles
        self._is_running  = True  # flag untuk stop

    # -----------------------------------------------------------
    # Metode stop: dipanggil dari GUI saat user klik tombol Stop
    # -----------------------------------------------------------
    def stop(self):
        self._is_running = False
        self.log_signal.emit("Worker: menerima perintah stop...")

    # -----------------------------------------------------------
    # Metode run: isi utama thread, dipanggil saat .start()
    # -----------------------------------------------------------
    def run(self):
        self.log_signal.emit("Thread scraping dimulai.")
        total_scraped = 0

        # === TAHAP 1: Kumpulkan link artikel ===
        self.progress_signal.emit(5, "Mengumpulkan link artikel...")
        self.log_signal.emit(f"Mencari link di: {self.url}")

        try:
            article_links = get_article_links(self.url, max_pages=self.max_pages)
        except Exception as e:
            self.log_signal.emit(f"ERROR saat mengambil link: {e}")
            self.finished_signal.emit(0)
            return

        if not article_links:
            self.log_signal.emit("Tidak ada link artikel yang ditemukan.")
            self.finished_signal.emit(0)
            return

        # Batasi jumlah artikel sesuai limit
        article_links = article_links[:self.max_articles]
        total_links = len(article_links)
        self.log_signal.emit(f"Ditemukan {total_links} link. Mulai scraping isi...")

        # === TAHAP 2: Scrape setiap artikel ===
        for i, link in enumerate(article_links):
            # Cek apakah user menekan Stop
            if not self._is_running:
                self.log_signal.emit("Scraping dihentikan.")
                break

            # Hitung progress (range 10% - 95%)
            persen = 10 + int((i / total_links) * 85)
            teks   = f"Scraping {i+1}/{total_links}: artikel..."
            self.progress_signal.emit(persen, teks)

            try:
                artikel = scrape_article(link)
            except Exception as e:
                self.log_signal.emit(f"  ERROR artikel {i+1}: {e}")
                artikel = None

            if artikel:
                self.result_signal.emit(artikel)  # kirim ke GUI untuk ditampilkan
                total_scraped += 1
                self.log_signal.emit(f"  ✓ [{i+1}/{total_links}] {artikel['judul'][:60]}...")
            else:
                self.log_signal.emit(f"  ✗ [{i+1}/{total_links}] Gagal / data kosong: {link}")

            # Delay sopan ke server (1-2 detik)
            time.sleep(1.5)

        # === TAHAP 3: Selesai ===
        self.progress_signal.emit(100, f"Selesai! {total_scraped} artikel berhasil")
        self.log_signal.emit(f"Total berhasil di-scrape: {total_scraped} artikel.")
        self.finished_signal.emit(total_scraped)
