# =============================================================
# worker.py
# Dibuat oleh: Rafy Ahmad Mustawan
# Fungsi:
# Menjalankan proses scraping di thread terpisah agar GUI tetap responsif dan tidak freeze saat scraping berlangsung.

import time
from PyQt5.QtCore import QThread, pyqtSignal

# Mengimpor fungsi scraping dari modul scraper
from scraper import get_article_links, scrape_article


class ScraperWorker(QThread):
    """
    Thread worker yang menjalankan proses scraping di background.

    Dengan menggunakan QThread, proses scraping tidak akan
    mengganggu GUI utama. Data hasil scraping serta progress
    akan dikirim ke GUI melalui signal.
    """

    # Signal untuk komunikasi dengan GUI
    progress_signal = pyqtSignal(int, str)  # Mengirim persen progress dan pesan
    result_signal = pyqtSignal(dict)        # Mengirim hasil satu artikel
    log_signal = pyqtSignal(str)            # Mengirim pesan log
    finished_signal = pyqtSignal(int)       # Mengirim jumlah artikel saat selesai

    def __init__(self, url, max_pages=2, max_articles=10):
        """
        Inisialisasi worker.

        Parameters:
            url          : halaman utama atau kategori berita
            max_pages    : jumlah halaman yang akan diambil
            max_articles : batas jumlah artikel yang diproses
        """
        super().__init__()
        self.url = url
        self.max_pages = max_pages
        self.max_articles = max_articles
        self._is_running = True  # Flag untuk menghentikan proses jika diperlukan

    # Dipanggil saat user menekan tombol Stop di GUI
    def stop(self):
        self._is_running = False
        self.log_signal.emit("Worker menerima perintah stop...")

    
    def run(self):
        self.log_signal.emit("Proses scraping dimulai.")
        total_scraped = 0

        # Ambil daftar link artikel
        self.progress_signal.emit(5, "Mengumpulkan link artikel...")
        self.log_signal.emit(f"Mencari link dari: {self.url}")

        try:
            article_links = get_article_links(self.url, max_pages=self.max_pages)
        except Exception as e:
            self.log_signal.emit(f"Terjadi error saat mengambil link: {e}")
            self.finished_signal.emit(0)
            return

        if not article_links:
            self.log_signal.emit("Tidak ada artikel yang ditemukan.")
            self.finished_signal.emit(0)
            return

        # Batasin jumlah artikel sesuai parameter
        article_links = article_links[:self.max_articles]
        total_links = len(article_links)

        self.log_signal.emit(f"Ditemukan {total_links} artikel. Mulai scraping...")

        # Scraping isi setiap artikel
        for i, link in enumerate(article_links):

            # Kalo user tekan tombol stop
            if not self._is_running:
                self.log_signal.emit("Scraping dihentikan oleh pengguna.")
                break

            # Hitung progress scraping
            persen = 10 + int((i / total_links) * 85)
            teks = f"Memproses artikel {i+1} dari {total_links}"
            self.progress_signal.emit(persen, teks)

            try:
                artikel = scrape_article(link)
            except Exception as e:
                self.log_signal.emit(f"Error saat scraping artikel {i+1}: {e}")
                artikel = None

            if artikel:
                # Kirim hasil artikel ke GUI
                self.result_signal.emit(artikel)
                total_scraped += 1
                self.log_signal.emit(f"✓ Artikel {i+1} berhasil diambil")
            else:
                self.log_signal.emit(f"✗ Gagal mengambil artikel: {link}")

            # Delay sedikit biar server tidak terbebani
            time.sleep(1.5)

        # Scraping selesai
        self.progress_signal.emit(100, f"Selesai! {total_scraped} artikel berhasil diambil")
        self.log_signal.emit(f"Total artikel yang berhasil diambil: {total_scraped}")
        self.finished_signal.emit(total_scraped)