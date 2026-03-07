#guiiii
import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QSpinBox, QGroupBox, QMessageBox, QTextEdit,
    QSplitter, QFrame
)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont, QColor


from worker import ScraperWorker
from exporter import export_to_csv, export_to_excel
from filter_date import filter_by_date


class MainWindow(QMainWindow):
    """
    Jendela utama aplikasi News Scraper.
    Berisi semua komponen GUI: input, tabel, log, dan kontrol.
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("📰 News Scraper - Kelompok 4")
        self.setMinimumSize(1000, 650)

        self.scraped_data = []
        self.worker = None  

        
        self._build_ui()

    #komponen ui
    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setSpacing(8)
        main_layout.setContentsMargins(10, 10, 10, 10)

    
        title_label = QLabel("C2 News Scraper")
        title_label.setFont(QFont("Poppins", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        
        main_layout.addWidget(self._build_input_panel())

        main_layout.addWidget(self._build_date_filter_panel())

        main_layout.addLayout(self._build_action_buttons())

        from PyQt5.QtWidgets import QProgressBar
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat("Siap")
        main_layout.addWidget(self.progress_bar)

        splitter = QSplitter(Qt.Vertical)

        # Tabel hasil
        self.table = self._build_table()
        splitter.addWidget(self.table)

        log_group = QGroupBox("Log")
        log_layout = QVBoxLayout(log_group)
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(120)
        self.log_text.setFont(QFont("Courier", 9))
        log_layout.addWidget(self.log_text)
        splitter.addWidget(log_group)

        splitter.setSizes([420, 120])
        main_layout.addWidget(splitter)


        self.statusBar().showMessage("Siap. Masukkan URL berita dan klik Mulai Scraping.")

    def _build_input_panel(self):
        group = QGroupBox("Input")
        layout = QVBoxLayout(group)

        url_row = QHBoxLayout()
        url_row.addWidget(QLabel("URL Berita:"))
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("Contoh: https://news.detik.com/berita")
        url_row.addWidget(self.url_input)
        layout.addLayout(url_row)


        opt_row = QHBoxLayout()
        opt_row.addWidget(QLabel("Maks. Halaman Pagination:"))
        self.spin_pages = QSpinBox()
        self.spin_pages.setRange(1, 10)
        self.spin_pages.setValue(2)
        opt_row.addWidget(self.spin_pages)

        opt_row.addSpacing(20)
        opt_row.addWidget(QLabel("Maks. Artikel:"))
        self.spin_limit = QSpinBox()
        self.spin_limit.setRange(1, 200)
        self.spin_limit.setValue(10)
        opt_row.addWidget(self.spin_limit)
        opt_row.addStretch()
        layout.addLayout(opt_row)

        return group

    def _build_date_filter_panel(self):
        from PyQt5.QtWidgets import QDateEdit, QCheckBox
        group = QGroupBox("Filter Tanggal (Opsional)")
        layout = QHBoxLayout(group)

        self.chk_filter = QCheckBox("Aktifkan filter tanggal")
        layout.addWidget(self.chk_filter)

        layout.addWidget(QLabel("Dari:"))
        self.date_start = QDateEdit()
        self.date_start.setCalendarPopup(True)
        self.date_start.setDate(QDate.currentDate().addDays(-7))
        self.date_start.setDisplayFormat("yyyy-MM-dd")
        layout.addWidget(self.date_start)

        layout.addWidget(QLabel("Sampai:"))
        self.date_end = QDateEdit()
        self.date_end.setCalendarPopup(True)
        self.date_end.setDate(QDate.currentDate())
        self.date_end.setDisplayFormat("yyyy-MM-dd")
        layout.addWidget(self.date_end)

        layout.addStretch()

        self.chk_filter.toggled.connect(self.date_start.setEnabled)
        self.chk_filter.toggled.connect(self.date_end.setEnabled)
        self.date_start.setEnabled(False)
        self.date_end.setEnabled(False)

        return group

    def _build_action_buttons(self):
        layout = QHBoxLayout()

        self.btn_start = QPushButton("▶  Mulai Scraping")
        self.btn_start.setStyleSheet("background-color: #4CAF50; color: white; padding: 6px 16px;")
        self.btn_start.clicked.connect(self.start_scraping)
        layout.addWidget(self.btn_start)

        self.btn_stop = QPushButton("⏹  Stop")
        self.btn_stop.setStyleSheet("background-color: #f44336; color: white; padding: 6px 16px;")
        self.btn_stop.setEnabled(False)
        self.btn_stop.clicked.connect(self.stop_scraping)
        layout.addWidget(self.btn_stop)

        layout.addSpacing(20)

        btn_csv = QPushButton("💾  Export CSV")
        btn_csv.clicked.connect(self.do_export_csv)
        layout.addWidget(btn_csv)

        btn_excel = QPushButton("📊  Export Excel")
        btn_excel.clicked.connect(self.do_export_excel)
        layout.addWidget(btn_excel)

        btn_clear = QPushButton("🗑  Bersihkan")
        btn_clear.clicked.connect(self.clear_table)
        layout.addWidget(btn_clear)

        layout.addStretch()
        return layout

    def _build_table(self):
        table = QTableWidget()
        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(["Judul", "Tanggal", "Isi (Ringkasan)", "URL"])
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        table.setColumnWidth(1, 110)
        table.setColumnWidth(3, 250)
        table.setEditTriggers(QTableWidget.NoEditTriggers)
        table.setSelectionBehavior(QTableWidget.SelectRows)
        table.setAlternatingRowColors(True)
        table.verticalHeader().setDefaultSectionSize(40)
        return table


    def start_scraping(self):
        url = self.url_input.text().strip()
        if not url:
            QMessageBox.warning(self, "Input Kosong", "Silakan masukkan URL berita terlebih dahulu.")
            return
        if not url.startswith(("http://", "https://")):
            QMessageBox.warning(self, "URL Tidak Valid", "URL harus dimulai dengan http:// atau https://")
            return

        max_pages = self.spin_pages.value()
        max_articles = self.spin_limit.value()

   
        self.scraped_data = []
        self.table.setRowCount(0)
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat("Memulai...")
        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.log("=" * 50)
        self.log(f"Mulai scraping: {url}")

        self.worker = ScraperWorker(url, max_pages, max_articles)
        self.worker.progress_signal.connect(self.on_progress)
        self.worker.result_signal.connect(self.on_article_found)
        self.worker.log_signal.connect(self.log)
        self.worker.finished_signal.connect(self.on_finished)
        self.worker.start()

 
    def stop_scraping(self):
        if self.worker and self.worker.isRunning():
            self.worker.stop()
            self.log("Scraping dihentikan oleh user.")
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)

    def on_progress(self, value, text):
        self.progress_bar.setValue(value)
        self.progress_bar.setFormat(text)


    def on_article_found(self, article):
       
        if self.chk_filter.isChecked():
            start = self.date_start.date().toString("yyyy-MM-dd")
            end   = self.date_end.date().toString("yyyy-MM-dd")
            if not filter_by_date(article, start, end):
                return  

        self.scraped_data.append(article)
        row = self.table.rowCount()
        self.table.insertRow(row)

        self.table.setItem(row, 0, QTableWidgetItem(article.get("judul", "")))
        self.table.setItem(row, 1, QTableWidgetItem(article.get("tanggal", "")))
        self.table.setItem(row, 2, QTableWidgetItem(article.get("isi", "")))

        url_item = QTableWidgetItem(article.get("url", ""))
        url_item.setForeground(QColor("#1565C0"))
        self.table.setItem(row, 3, url_item)

        self.statusBar().showMessage(f"Ditemukan {len(self.scraped_data)} artikel")

  
    def on_finished(self, total):
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.progress_bar.setValue(100)
        self.progress_bar.setFormat(f"Selesai! {total} artikel diproses")
        self.log(f"Scraping selesai. Ditampilkan: {len(self.scraped_data)} artikel.")
        self.statusBar().showMessage(f"Selesai. {len(self.scraped_data)} artikel berhasil di-scrape.")

 
    def do_export_csv(self):
        if not self.scraped_data:
            QMessageBox.information(self, "Kosong", "Belum ada data untuk di-export.")
            return
        path = export_to_csv(self.scraped_data, parent=self)
        if path:
            self.log(f"Data berhasil disimpan ke: {path}")


    def do_export_excel(self):
        if not self.scraped_data:
            QMessageBox.information(self, "Kosong", "Belum ada data untuk di-export.")
            return
        path = export_to_excel(self.scraped_data, parent=self)
        if path:
            self.log(f"Data berhasil disimpan ke: {path}")


    def clear_table(self):
        self.table.setRowCount(0)
        self.scraped_data = []
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat("Siap")
        self.log_text.clear()
        self.statusBar().showMessage("Tabel dikosongkan.")

 
    def log(self, message):
        self.log_text.append(message)
    
        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())



def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
