# lib
import sys
from PyQt5.QtWidgets import (
        QApplication, QMainWindow, QWidget,
        QHBoxLayout, QVBoxLayout,
        QFrame, QLabel, QPushButton,
        QLineEdit, QSpinBox, QCheckBox,
        QStackedWidget, QScrollArea,
        QTableWidget, QTableWidgetItem,
        QHeaderView, QTextEdit,
        QDialog, QProgressBar,
        QFileDialog, QMessageBox,
        QAbstractItemView,
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer, QDateTime
from PyQt5.QtGui import QFont, QColor, QPalette
from worker import ScraperWorker
from exporter import export_to_csv, export_to_excel


#warna warnik

BG       = "#0a0f1e"
SURFACE  = "#0f172a"
SURFACE2 = "#1e293b"
BORDER   = "#1e293b"
BORDER2  = "#334155"
TEXT     = "#ffffff"
MUTED    = "#94a3b8"
BLUE     = "#3b82f6"
PURPLE   = "#9333ea"
GREEN    = "#22c55e"
RED      = "#ef4444"
YELLOW   = "#f59e0b"

GRAD_BLUE_PURPLE = "qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #2563eb,stop:1 #9333ea)"
GRAD_RED_ORANGE  = "qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #dc2626,stop:1 #ea580c)"
GRAD_GREEN       = "qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #16a34a,stop:1 #059669)"


#widget apa aja

def card(parent=None):
#kotak
    f = QFrame(parent)
    f.setStyleSheet(f"""
        QFrame {{
            background-color: {SURFACE};
            border: 1px solid {BORDER2};
            border-radius: 12px;
        }}
    """)
    return f

def styled_input(placeholder="", height=40):
    # input bang
    w = QLineEdit()
    w.setPlaceholderText(placeholder)
    w.setFixedHeight(height)
    w.setStyleSheet(f"""
        QLineEdit {{
            background-color: #020817;
            border: 1px solid {BORDER2};
            border-radius: 8px;
            color: {TEXT};
            font-size: 13px;
            padding: 0px 12px;
        }}
        QLineEdit:focus {{ border: 1px solid {BLUE}; }}
        QLineEdit:disabled {{ color: {MUTED}; }}
    """)
    return w

def styled_spinbox(min_val=1, max_val=200, default=50):
    # input angka tombol
    w = QSpinBox()
    w.setRange(min_val, max_val)
    w.setValue(default)
    w.setFixedHeight(40)
    w.setStyleSheet(f"""
        QSpinBox {{
            background-color: #020817;
            border: 1px solid {BORDER2};
            border-radius: 8px;
            color: {TEXT};
            font-size: 13px;
            padding: 0px 12px;
        }}
        QSpinBox:focus {{ border: 1px solid {BLUE}; }}
        QSpinBox::up-button, QSpinBox::down-button {{
            background: {SURFACE2}; border: none; width: 20px;
        }}
    """)
    return w

def section_title(text):
    l = QLabel(text)
    l.setStyleSheet(f"color:{TEXT};font-size:22px;font-weight:bold;background:transparent;border:none;")
    return l

def muted_label(text):
    l = QLabel(text)
    l.setStyleSheet(f"color:{MUTED};font-size:13px;background:transparent;border:none;")
    return l

def field_label(text):
    l = QLabel(text)
    l.setStyleSheet(f"color:{TEXT};font-size:13px;font-weight:600;background:transparent;border:none;")
    return l

def gradient_button(text, gradient=None, height=44):
    if gradient is None:
        gradient = GRAD_BLUE_PURPLE
    b = QPushButton(text)
    b.setFixedHeight(height)
    b.setCursor(Qt.PointingHandCursor)
    b.setStyleSheet(f"""
        QPushButton {{
            background: {gradient};
            color: white; border: none;
            border-radius: 10px;
            font-size: 14px; font-weight: bold;
        }}
        QPushButton:disabled {{ opacity: 0.4; }}
    """)
    return b

# on off
def toggle_switch():
    cb = QCheckBox()
    cb.setFixedSize(50, 26)
    cb.setStyleSheet(f"""
        QCheckBox {{ background: transparent; border: none; }}
        QCheckBox::indicator {{
            width: 44px; height: 24px;
            border-radius: 12px;
            background-color: {BORDER2};
            border: none;
        }}
        QCheckBox::indicator:checked {{
            background: {GRAD_BLUE_PURPLE};
        }}
    """)
    return cb

class ArticleDialog(QDialog):
    def __init__(self, article, parent=None):
        super().__init__(parent)
        self.setWindowTitle(article.get("title", article.get("judul", "Article")))
        self.setMinimumSize(800, 620)
        self.setStyleSheet(f"background-color: {SURFACE}; color: {TEXT};")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # header: judul, tanggal
        header = QFrame()
        header.setStyleSheet(f"background-color:{SURFACE}; border-bottom: 1px solid {BORDER2};")
        header.setMinimumHeight(90)
        hl = QVBoxLayout(header)
        hl.setContentsMargins(28, 18, 28, 18)
        hl.setSpacing(8)

        title_lbl = QLabel(article.get("title", article.get("judul", "")))
        title_lbl.setWordWrap(True)
        title_lbl.setStyleSheet(f"color:{TEXT};font-size:17px;font-weight:bold;background:transparent;border:none;")

        meta_row = QHBoxLayout()
        source_badge = QLabel(f"  {article.get('source', '')}  ")
        source_badge.setStyleSheet(f"color:{BLUE};background:rgba(59,130,246,0.15);border:1px solid rgba(59,130,246,0.3);border-radius:5px;font-size:11px;padding:2px;")
        date_lbl = QLabel(f"📅  {article.get('date', article.get('tanggal', ''))}")
        date_lbl.setStyleSheet(f"color:{MUTED};font-size:12px;background:transparent;border:none;")
        meta_row.addWidget(source_badge)
        meta_row.addSpacing(10)
        meta_row.addWidget(date_lbl)
        meta_row.addStretch()

        hl.addWidget(title_lbl)
        hl.addLayout(meta_row)
        layout.addWidget(header)

        # body: isi artikel, bisa discroll
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet(f"QScrollArea {{ border: none; background: {SURFACE}; }}")

        body_widget = QWidget()
        body_widget.setStyleSheet(f"background-color: {SURFACE};")
        bl = QVBoxLayout(body_widget)
        bl.setContentsMargins(28, 24, 28, 24)

        full = article.get("fullContent", article.get("isi", article.get("content", "")))
        body_text = QLabel(full)
        body_text.setWordWrap(True)
        body_text.setStyleSheet(f"color:#cbd5e1;font-size:14px;background:transparent;border:none;")
        body_text.setTextInteractionFlags(Qt.TextSelectableByMouse)
        bl.addWidget(body_text)
        bl.addStretch()

        scroll.setWidget(body_widget)
        layout.addWidget(scroll)

        # ── FOOTER: URL + tombol close ──
        footer = QFrame()
        footer.setFixedHeight(60)
        footer.setStyleSheet(f"background-color:#020817; border-top: 1px solid {BORDER2};")
        fl = QHBoxLayout(footer)
        fl.setContentsMargins(28, 0, 28, 0)

        url_lbl = QLabel(article.get("url", ""))
        url_lbl.setStyleSheet(f"color:{BLUE};font-size:11px;background:transparent;border:none;")

        close_btn = QPushButton("Close")
        close_btn.setFixedSize(90, 34)
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent; color: {MUTED};
                border: 1px solid {BORDER2}; border-radius: 7px; font-size: 13px;
            }}
            QPushButton:hover {{ background: {SURFACE2}; color: {TEXT}; }}
        """)
        close_btn.clicked.connect(self.accept)

        fl.addWidget(url_lbl)
        fl.addStretch()
        fl.addWidget(close_btn)
        layout.addWidget(footer)

#halamannn pertama gang

class ScraperPanel(QWidget):
    # Signal untuk kirim config ke MainWindow
    start_signal  = pyqtSignal(dict)
    stop_signal   = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"background-color:{BG};")
        self.is_scraping = False

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet(f"QScrollArea {{ border:none; background:transparent; }}")
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        inner = QWidget()
        inner.setStyleSheet(f"background-color:{BG};")
        layout = QVBoxLayout(inner)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(20)

        layout.addWidget(section_title("Web Scraper Configuration"))
        layout.addWidget(muted_label("Configure your news scraping parameters"))

        # card 1: url + max articles + max pages
        c1 = card()
        c1l = QVBoxLayout(c1)
        c1l.setContentsMargins(24, 20, 24, 20)
        c1l.setSpacing(14)

        c1l.addWidget(field_label("Target URL"))
        self.url_input = styled_input("https://news.detik.com/berita")
        self.url_input.setText("https://news.detik.com/berita")
        c1l.addWidget(self.url_input)

        row = QHBoxLayout()
        row.setSpacing(16)
        left = QVBoxLayout()
        left.addWidget(field_label("Max Articles"))
        self.max_articles = styled_spinbox(1, 200, 10)
        left.addWidget(self.max_articles)
        right = QVBoxLayout()
        right.addWidget(field_label("Max Pages"))
        self.max_pages = styled_spinbox(1, 10, 2)
        right.addWidget(self.max_pages)
        row.addLayout(left)
        row.addLayout(right)
        c1l.addLayout(row)
        layout.addWidget(c1)

        # card 2: date filter toggle yang expand
        c2 = card()
        c2l = QVBoxLayout(c2)
        c2l.setContentsMargins(24, 20, 24, 20)
        c2l.setSpacing(14)

        date_header = QHBoxLayout()
        date_header.addWidget(field_label("📅  Date Filter"))
        date_header.addStretch()
        self.date_toggle = toggle_switch()
        self.date_toggle.toggled.connect(self._toggle_date)
        date_header.addWidget(self.date_toggle)
        c2l.addLayout(date_header)

        self.date_section = QWidget()
        self.date_section.setStyleSheet("background:transparent;border:none;")
        ds = QHBoxLayout(self.date_section)
        ds.setContentsMargins(0, 0, 0, 0)
        ds.setSpacing(16)

        s_col = QVBoxLayout()
        s_col.addWidget(muted_label("Start Date"))
        self.date_start = styled_input("2026-03-01")
        self.date_start.setText("2026-03-01")
        s_col.addWidget(self.date_start)

        e_col = QVBoxLayout()
        e_col.addWidget(muted_label("End Date"))
        self.date_end = styled_input("2026-03-07")
        self.date_end.setText("2026-03-07")
        e_col.addWidget(self.date_end)

        ds.addLayout(s_col)
        ds.addLayout(e_col)
        self.date_section.setVisible(False)
        c2l.addWidget(self.date_section)
        layout.addWidget(c2)

        # card 3: advanced options
        c3 = card()
        c3l = QVBoxLayout(c3)
        c3l.setContentsMargins(24, 20, 24, 20)
        c3l.setSpacing(10)
        c3l.addWidget(field_label("⚙️  Advanced Options"))

        self._adv_toggles = {}
        for label_text, default in [("Multi-threading", True), ("Enable Logging", True), ("Handle Pagination", True)]:
            row_frame = QFrame()
            row_frame.setFixedHeight(52)
            row_frame.setStyleSheet(f"background-color:#020817;border:1px solid {BORDER2};border-radius:8px;")
            rl = QHBoxLayout(row_frame)
            rl.setContentsMargins(16, 0, 16, 0)
            lbl = muted_label(label_text)
            lbl.setStyleSheet(lbl.styleSheet() + "border:none;background:transparent;")
            sw = toggle_switch()
            sw.setChecked(default)
            rl.addWidget(lbl)
            rl.addStretch()
            rl.addWidget(sw)
            c3l.addWidget(row_frame)
            self._adv_toggles[label_text] = sw
        layout.addWidget(c3)

        # tombol start/stop
        self.start_btn = gradient_button("▶   Start Scraping", GRAD_BLUE_PURPLE, 52)
        self.start_btn.setStyleSheet(self.start_btn.styleSheet() + "font-size:16px;")
        self.start_btn.clicked.connect(self.toggle_scraping)
        layout.addWidget(self.start_btn)

        # progress bar (tersembunyi dulu)
        self.progress_section = QWidget()
        self.progress_section.setStyleSheet("background:transparent;border:none;")
        ps = QVBoxLayout(self.progress_section)
        ps.setContentsMargins(0, 0, 0, 0)
        ps.setSpacing(6)

        prog_row = QHBoxLayout()
        self.prog_status = muted_label("Scraping in progress...")
        self.prog_pct = QLabel("0%")
        self.prog_pct.setStyleSheet(f"color:{BLUE};font-size:13px;font-weight:bold;background:transparent;border:none;")
        prog_row.addWidget(self.prog_status)
        prog_row.addStretch()
        prog_row.addWidget(self.prog_pct)

        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedHeight(6)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setStyleSheet(f"""
            QProgressBar {{ background-color:{BORDER2}; border-radius:3px; border:none; }}
            QProgressBar::chunk {{ background:{GRAD_BLUE_PURPLE}; border-radius:3px; }}
        """)
        ps.addLayout(prog_row)
        ps.addWidget(self.progress_bar)
        self.progress_section.setVisible(False)
        layout.addWidget(self.progress_section)

        # card sukses (tersembunyi dulu, muncul waktu selesai)
        self.success_card = card()
        self.success_card.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 rgba(22,163,74,0.2),stop:1 rgba(5,150,105,0.2));
                border:1px solid rgba(34,197,94,0.3); border-radius:12px;
            }}
        """)
        sc = QHBoxLayout(self.success_card)
        sc.setContentsMargins(20, 16, 20, 16)

        ic = QLabel("✅")
        ic.setFixedSize(48, 48)
        ic.setAlignment(Qt.AlignCenter)
        ic.setStyleSheet("font-size:24px;background:transparent;border:none;")

        sc_text = QVBoxLayout()
        sc_h = QLabel("Scraping Complete!")
        sc_h.setStyleSheet(f"color:{TEXT};font-size:15px;font-weight:bold;background:transparent;border:none;")
        sc_s = QLabel("Successfully scraped all articles")
        sc_s.setStyleSheet(f"color:#86efac;font-size:12px;background:transparent;border:none;")
        sc_text.addWidget(sc_h)
        sc_text.addWidget(sc_s)

        self.view_results_btn = gradient_button("View Results", GRAD_GREEN, 38)
        self.view_results_btn.setFixedWidth(130)

        sc.addWidget(ic)
        sc.addLayout(sc_text)
        sc.addStretch()
        sc.addWidget(self.view_results_btn)
        self.success_card.setVisible(False)
        layout.addWidget(self.success_card)

        layout.addStretch()
        scroll.setWidget(inner)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

    def _toggle_date(self, on):
        self.date_section.setVisible(on)

    def get_config(self):
        return {
            "url":          self.url_input.text().strip(),
            "max_articles": self.max_articles.value(),
            "max_pages":    self.max_pages.value(),
            "date_filter":  self.date_toggle.isChecked(),
            "date_start":   self.date_start.text().strip(),
            "date_end":     self.date_end.text().strip(),
            "multithreading":    self._adv_toggles["Multi-threading"].isChecked(),
            "enable_logging":    self._adv_toggles["Enable Logging"].isChecked(),
            "handle_pagination": self._adv_toggles["Handle Pagination"].isChecked(),
        }

    def toggle_scraping(self):
        self.is_scraping = not self.is_scraping
        if self.is_scraping:
            self.start_btn.setText("⏹   Stop Scraping")
            self.start_btn.setStyleSheet(f"QPushButton {{ background:{GRAD_RED_ORANGE}; color:white; border:none; border-radius:10px; font-size:16px; font-weight:bold; }}")
            self.progress_section.setVisible(True)
            self.success_card.setVisible(False)
            self.progress_bar.setValue(0)
            self.prog_pct.setText("0%")
            self.start_signal.emit(self.get_config())
        else:
            self.stop_signal.emit()
            self._reset_start_btn()
            self.progress_section.setVisible(False)

    def on_scraping_done(self):
        self.is_scraping = False
        self._reset_start_btn()
        self.progress_section.setVisible(False)
        self.success_card.setVisible(True)

    def _reset_start_btn(self):
        self.start_btn.setText("▶   Start Scraping")
        self.start_btn.setStyleSheet(f"QPushButton {{ background:{GRAD_BLUE_PURPLE}; color:white; border:none; border-radius:10px; font-size:16px; font-weight:bold; }}")

    def set_progress(self, value, text=""):
        self.progress_bar.setValue(value)
        self.prog_pct.setText(f"{value}%")
        if text:
            self.prog_status.setText(text)

# panel hasilll

class ResultsPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"background-color:{BG};")
        self._all_articles = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(20)

        header = QHBoxLayout()
        title_col = QVBoxLayout()
        title_col.addWidget(section_title("Scraped Articles"))
        self.subtitle = muted_label("0 articles found")
        title_col.addWidget(self.subtitle)

        self.search_input = styled_input("🔍  Search articles...", 40)
        self.search_input.setFixedWidth(280)
        self.search_input.textChanged.connect(self._filter)

        header.addLayout(title_col)
        header.addStretch()
        header.addWidget(self.search_input)
        layout.addLayout(header)

        # 4 stat cards di atas tabel
        stats_row = QHBoxLayout()
        stats_row.setSpacing(12)
        self._stat_labels = {}
        for key, color, icon, label in [
            ("total",   "#3b82f6", "📄", "Total Articles"),
            ("sources", "#9333ea", "🌐", "Sources"),
            ("success", "#22c55e", "✅", "Success Rate"),
            ("latest",  "#f97316", "📅", "Latest Date"),
        ]:
            sc = card()
            sc.setFixedHeight(72)
            sl = QHBoxLayout(sc)
            sl.setContentsMargins(14, 0, 14, 0)
            ic = QLabel(icon)
            ic.setFixedSize(36, 36)
            ic.setAlignment(Qt.AlignCenter)
            ic.setStyleSheet(f"font-size:18px;background:transparent;border:none;")
            sv = QVBoxLayout()
            num = QLabel("0")
            num.setStyleSheet(f"color:{TEXT};font-size:20px;font-weight:bold;background:transparent;border:none;")
            lbl_w = QLabel(label)
            lbl_w.setStyleSheet(f"color:{MUTED};font-size:10px;background:transparent;border:none;")
            sv.addWidget(num)
            sv.addWidget(lbl_w)
            sl.addWidget(ic)
            sl.addSpacing(8)
            sl.addLayout(sv)
            sl.addStretch()
            stats_row.addWidget(sc)
            self._stat_labels[key] = num
        layout.addLayout(stats_row)

        # tabel
        table_card = card()
        table_card.setStyleSheet(f"QFrame {{ background-color:{SURFACE}; border:1px solid {BORDER2}; border-radius:12px; }}")
        tl = QVBoxLayout(table_card)
        tl.setContentsMargins(0, 0, 0, 0)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["#", "Title", "Date", "Source", "Preview", "Action"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Stretch)
        self.table.setColumnWidth(0, 44)
        self.table.setColumnWidth(2, 100)
        self.table.setColumnWidth(3, 100)
        self.table.setColumnWidth(5, 80)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.verticalHeader().setDefaultSectionSize(52)
        self.table.setStyleSheet(f"""
            QTableWidget {{ background-color:{SURFACE}; border:none; color:{TEXT}; font-size:13px; outline:none; }}
            QTableWidget::item {{ padding:8px 12px; border-bottom:1px solid {BORDER}; color:{MUTED}; }}
            QTableWidget::item:selected {{ background-color:rgba(59,130,246,0.12); color:{TEXT}; }}
            QHeaderView::section {{ background-color:#020817; color:{MUTED}; font-size:11px; font-weight:600; padding:10px 12px; border:none; border-bottom:1px solid {BORDER2}; }}
            QScrollBar:vertical {{ background:{SURFACE}; width:6px; border:none; }}
            QScrollBar::handle:vertical {{ background:{BORDER2}; border-radius:3px; }}
        """)
        tl.addWidget(self.table)
        layout.addWidget(table_card)

    def load_articles(self, articles):
        self._all_articles = articles
        self._render(articles)
        self._stat_labels["total"].setText(str(len(articles)))
        sources = len(set(a.get("source", a.get("url", "").split("/")[2] if a.get("url") else "") for a in articles))
        self._stat_labels["sources"].setText(str(sources))
        self._stat_labels["success"].setText("100%")
        dates = [a.get("date", a.get("tanggal", "")) for a in articles if a.get("date") or a.get("tanggal")]
        self._stat_labels["latest"].setText(max(dates) if dates else "—")

    def _filter(self, query):
        q = query.lower()
        filtered = [a for a in self._all_articles
                    if q in a.get("title",   a.get("judul",   "")).lower()
                    or q in a.get("content", a.get("isi",     "")).lower()]
        self._render(filtered)
        self.subtitle.setText(f"{len(filtered)} articles found" + (f" (filtered from {len(self._all_articles)})" if query else ""))

    def _render(self, articles):
        self.table.setRowCount(0)
        for i, art in enumerate(articles):
            r = self.table.rowCount()
            self.table.insertRow(r)

            num = QTableWidgetItem(str(i + 1))
            num.setForeground(QColor(MUTED))
            num.setFont(QFont("Courier", 11))
            self.table.setItem(r, 0, num)

            title = QTableWidgetItem(art.get("title", art.get("judul", "")))
            title.setForeground(QColor(TEXT))
            self.table.setItem(r, 1, title)

            date = QTableWidgetItem(art.get("date", art.get("tanggal", "")))
            date.setForeground(QColor(MUTED))
            self.table.setItem(r, 2, date)

            src = QTableWidgetItem(art.get("source", ""))
            src.setForeground(QColor(BLUE))
            self.table.setItem(r, 3, src)

            preview = QTableWidgetItem(art.get("content", art.get("isi", ""))[:80] + "...")
            preview.setForeground(QColor(MUTED))
            self.table.setItem(r, 4, preview)

            read_btn = QPushButton("👁  Read")
            read_btn.setCursor(Qt.PointingHandCursor)
            read_btn.setStyleSheet(f"""
                QPushButton {{ background:rgba(59,130,246,0.1); color:{BLUE}; border:1px solid rgba(59,130,246,0.3); border-radius:6px; font-size:12px; font-weight:600; padding:4px 10px; }}
                QPushButton:hover {{ background:rgba(59,130,246,0.2); }}
            """)
            read_btn.clicked.connect(lambda _, a=art: ArticleDialog(a, self).exec_())
            btn_container = QWidget()
            btn_container.setStyleSheet(f"background-color:{SURFACE}; border:none;")
            btn_layout = QHBoxLayout(btn_container)
            btn_layout.setContentsMargins(8, 8, 8, 8)
            btn_layout.addWidget(read_btn)
            self.table.setCellWidget(r, 5, btn_container)

        self.subtitle.setText(f"{len(articles)} articles found")

# panel logs

class LogsPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"background-color:{BG};")
        self._log_count = {"total": 0, "success": 0, "warning": 0, "error": 0}

        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(20)

        header = QHBoxLayout()
        hv = QVBoxLayout()
        hv.addWidget(section_title("System Logs"))
        hv.addWidget(muted_label("Real-time scraping activity monitor"))
        live_row = QHBoxLayout()
        dot = QLabel("●")
        dot.setStyleSheet(f"color:{GREEN};font-size:14px;background:transparent;border:none;")
        live_lbl = QLabel("Live")
        live_lbl.setStyleSheet(f"color:{GREEN};font-size:13px;font-weight:600;background:transparent;border:none;")
        live_row.addWidget(dot)
        live_row.addWidget(live_lbl)
        live_row.addStretch()
        header.addLayout(hv)
        header.addStretch()
        header.addLayout(live_row)
        layout.addLayout(header)

        # stat cards
        stats_row = QHBoxLayout()
        stats_row.setSpacing(12)
        self._counts = {}
        for key, color, icon, label in [
            ("total",   MUTED,  "💻", "Total Logs"),
            ("success", GREEN,  "✅", "Success"),
            ("warning", YELLOW, "⚠️", "Warnings"),
            ("error",   RED,    "❌", "Errors"),
        ]:
            sc = card()
            sc.setFixedHeight(68)
            sl = QHBoxLayout(sc)
            sl.setContentsMargins(14, 0, 14, 0)
            ic = QLabel(icon)
            ic.setStyleSheet("font-size:18px;background:transparent;border:none;")
            sv = QVBoxLayout()
            num = QLabel("0")
            num.setStyleSheet(f"color:{TEXT};font-size:20px;font-weight:bold;background:transparent;border:none;")
            lbl_w = QLabel(label)
            lbl_w.setStyleSheet(f"color:{MUTED};font-size:10px;background:transparent;border:none;")
            sv.addWidget(num)
            sv.addWidget(lbl_w)
            sl.addWidget(ic)
            sl.addSpacing(8)
            sl.addLayout(sv)
            sl.addStretch()
            stats_row.addWidget(sc)
            self._counts[key] = num
        layout.addLayout(stats_row)

        log_card = card()
        lc = QVBoxLayout(log_card)
        lc.setContentsMargins(0, 0, 0, 0)
        lc.setSpacing(0)

        log_header = QFrame()
        log_header.setFixedHeight(44)
        log_header.setStyleSheet(f"background:transparent;border-bottom:1px solid {BORDER2};")
        lh = QHBoxLayout(log_header)
        lh.setContentsMargins(16, 0, 16, 0)
        lh.addWidget(muted_label("💻  Console Output"))
        lh.addStretch()
        lc.addWidget(log_header)

        self.log_area = QTextEdit()
        self.log_area.setReadOnly(True)
        self.log_area.setFont(QFont("Courier New", 11))
        self.log_area.setStyleSheet(f"""
            QTextEdit {{ background-color:{SURFACE}; border:none; color:{MUTED}; padding:12px 16px; }}
            QScrollBar:vertical {{ background:{SURFACE}; width:6px; border:none; }}
            QScrollBar::handle:vertical {{ background:{BORDER2}; border-radius:3px; }}
        """)
        lc.addWidget(self.log_area)
        layout.addWidget(log_card)

        # isi log awal
        for level, msg in [
            ("info",    "Scraper initialized successfully"),
            ("info",    "Ready. Configure settings and press Start Scraping."),
        ]:
            self.add_log(level, msg)

    def add_log(self, level, message):
        ts = QDateTime.currentDateTime().toString("hh:mm:ss")
        colors  = {"info": BLUE, "success": GREEN, "warning": YELLOW, "error": RED}
        icons   = {"info": "ℹ", "success": "✓", "warning": "⚠", "error": "✗"}
        c    = colors.get(level, MUTED)
        icon = icons.get(level, "•")
        self.log_area.append(
            f'<span style="color:{MUTED}">{ts}</span>  '
            f'<span style="color:{c};font-weight:bold">{icon} {level.upper()}</span>  '
            f'<span style="color:#cbd5e1">{message}</span>'
        )
        self.log_area.verticalScrollBar().setValue(self.log_area.verticalScrollBar().maximum())
        self._log_count["total"] += 1
        if level in self._log_count:
            self._log_count[level] += 1
        for k, v in self._log_count.items():
            self._counts[k].setText(str(v))

class ExportPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"background-color:{BG};")
        self._articles = []

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet(f"QScrollArea {{ border:none; background:transparent; }}")
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        inner = QWidget()
        inner.setStyleSheet(f"background-color:{BG};")
        layout = QVBoxLayout(inner)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(20)

        layout.addWidget(section_title("Export Data"))
        layout.addWidget(muted_label("Download your scraped articles in various formats"))

        # summary card
        summary = card()
        summary.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 rgba(37,99,235,0.15),stop:1 rgba(147,51,234,0.1));
                border:1px solid rgba(59,130,246,0.25); border-radius:12px;
            }}
        """)
        sc = QHBoxLayout(summary)
        sc.setContentsMargins(24, 20, 24, 20)
        sc_info = QVBoxLayout()
        sc_info.addWidget(muted_label("Ready to Export"))
        self.sc_count = QLabel("0 Articles")
        self.sc_count.setStyleSheet(f"color:{TEXT};font-size:28px;font-weight:bold;background:transparent;border:none;")
        sc_info.addWidget(self.sc_count)
        sc_icon = QLabel("💾")
        sc_icon.setFixedSize(60, 60)
        sc_icon.setAlignment(Qt.AlignCenter)
        sc_icon.setStyleSheet(f"font-size:30px;background:rgba(59,130,246,0.15);border-radius:16px;border:none;")
        sc.addLayout(sc_info)
        sc.addStretch()
        sc.addWidget(sc_icon)
        layout.addWidget(summary)

        # 4 export format cards
        grid = QHBoxLayout()
        grid.setSpacing(16)
        for icon, title, desc, grad, fmt in [
            ("📄", "Export to CSV",   "Compatible with Excel and Google Sheets", GRAD_GREEN,       "CSV"),
            ("📊", "Export to Excel", "Microsoft Excel workbook with formatting", GRAD_BLUE_PURPLE, "Excel"),
            ("📋", "Export to JSON",  "JSON format for developers",               "qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #9333ea,stop:1 #ec4899)", "JSON"),
            ("📝", "Export to TXT",   "Plain text file with article data",        GRAD_RED_ORANGE,  "TXT"),
        ]:
            ec = card()
            ecl = QVBoxLayout(ec)
            ecl.setContentsMargins(20, 20, 20, 20)
            ecl.setSpacing(10)
            ic_box = QLabel(icon)
            ic_box.setFixedSize(44, 44)
            ic_box.setAlignment(Qt.AlignCenter)
            ic_box.setStyleSheet(f"font-size:20px;background:{grad};border-radius:10px;border:none;")
            t = QLabel(title)
            t.setStyleSheet(f"color:{TEXT};font-size:14px;font-weight:bold;background:transparent;border:none;")
            d = QLabel(desc)
            d.setWordWrap(True)
            d.setStyleSheet(f"color:{MUTED};font-size:12px;background:transparent;border:none;")
            btn = QPushButton(f"⬇  {fmt}")
            btn.setFixedHeight(36)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setStyleSheet(f"QPushButton {{ background:{grad}; color:white; border:none; border-radius:8px; font-size:13px; font-weight:bold; }} QPushButton:hover {{ opacity:0.85; }}")
            btn.clicked.connect(lambda _, f=fmt: self._do_export(f))
            ecl.addWidget(ic_box)
            ecl.addWidget(t)
            ecl.addWidget(d)
            ecl.addStretch()
            ecl.addWidget(btn)
            grid.addWidget(ec)
        layout.addLayout(grid)
        layout.addStretch()

        scroll.setWidget(inner)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

    def set_articles(self, articles):
        self._articles = articles
        self.sc_count.setText(f"{len(articles)} Articles")

    def _do_export(self, fmt):
        if not self._articles:
            QMessageBox.information(self, "No Data", "No articles to export. Run a scrape first.")
            return

        if fmt == "CSV":
            export_to_csv(self._articles, parent=self)
        elif fmt == "Excel":
            export_to_excel(self._articles, parent=self)
        elif fmt == "JSON":
            import json
            default_name = f"articles_{QDateTime.currentDateTime().toString('yyyyMMdd_hhmmss')}.json"
            path, _ = QFileDialog.getSaveFileName(self, "Save JSON", default_name, "JSON Files (*.json)")
            if path:
                if not path.endswith(".json"):
                    path += ".json"
                try:
                    with open(path, "w", encoding="utf-8") as f:
                        json.dump(self._articles, f, ensure_ascii=False, indent=2)
                    QMessageBox.information(self, "Exported", f"Saved to:\n{path}")
                except Exception as e:
                    QMessageBox.critical(self, "Export Failed", f"Error: {e}")
        elif fmt == "TXT":
            default_name = f"articles_{QDateTime.currentDateTime().toString('yyyyMMdd_hhmmss')}.txt"
            path, _ = QFileDialog.getSaveFileName(self, "Save TXT", default_name, "Text Files (*.txt)")
            if path:
                if not path.endswith(".txt"):
                    path += ".txt"
                try:
                    with open(path, "w", encoding="utf-8") as f:
                        for i, art in enumerate(self._articles, 1):
                            f.write(f"{'='*60}\n")
                            f.write(f"Article {i}\n")
                            f.write(f"Title  : {art.get('judul', art.get('title', ''))}\n")
                            f.write(f"Date   : {art.get('tanggal', art.get('date', ''))}\n")
                            f.write(f"URL    : {art.get('url', '')}\n")
                            f.write(f"\n{art.get('isi', art.get('content', ''))}\n\n")
                    QMessageBox.information(self, "Exported", f"Saved to:\n{path}")
                except Exception as e:
                    QMessageBox.critical(self, "Export Failed", f"Error: {e}")

#panel settingbfwcrvrgt

class SettingsPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"background-color:{BG};")

        self._settings = {}

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet(f"QScrollArea {{ border:none; background:transparent; }}")
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        inner = QWidget()
        inner.setStyleSheet(f"background-color:{BG};")
        layout = QVBoxLayout(inner)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(20)

        layout.addWidget(section_title("Settings"))
        layout.addWidget(muted_label("Configure application preferences"))

        for sec_title_text, color, fields in [
            ("⚡  Performance", YELLOW, [
                ("Number of Threads",       "4",    "spin"),
                ("Request Delay (ms)",      "1000", "spin"),
                ("Page Load Timeout (sec)", "30",   "spin"),
            ]),
            ("⚙️  Scraper Config", BLUE, [
                ("Auto-detect Pagination", True,  "toggle"),
                ("Extract Images",         False, "toggle"),
                ("Remove HTML Tags",       True,  "toggle"),
                ("Skip Duplicates",        True,  "toggle"),
            ]),
            ("🛡  Error Handling", GREEN, [
                ("Max Retry Attempts", "3",  "spin"),
                ("Continue on Error",  True, "toggle"),
                ("Save Error Logs",    True, "toggle"),
            ]),
        ]:
            c = card()
            cl = QVBoxLayout(c)
            cl.setContentsMargins(24, 20, 24, 20)
            cl.setSpacing(12)
            t = QLabel(sec_title_text)
            t.setStyleSheet(f"color:{color};font-size:15px;font-weight:bold;background:transparent;border:none;")
            cl.addWidget(t)

            for label_text, default, kind in fields:
                if kind == "spin":
                    col = QVBoxLayout()
                    col.addWidget(muted_label(label_text))
                    sb = styled_spinbox(0, 10000, int(default))
                    col.addWidget(sb)
                    cl.addLayout(col)
                    self._settings[label_text] = sb
                else:
                    row_f = QFrame()
                    row_f.setFixedHeight(54)
                    row_f.setStyleSheet(f"background:#020817;border:1px solid {BORDER2};border-radius:8px;")
                    rl = QHBoxLayout(row_f)
                    rl.setContentsMargins(16, 0, 16, 0)
                    lbl = QLabel(label_text)
                    lbl.setStyleSheet(f"color:{TEXT};font-size:13px;font-weight:600;background:transparent;border:none;")
                    sw = toggle_switch()
                    sw.setChecked(default)
                    rl.addWidget(lbl)
                    rl.addStretch()
                    rl.addWidget(sw)
                    cl.addWidget(row_f)
                    self._settings[label_text] = sw

            layout.addWidget(c)

        save_btn = gradient_button("⚙️   Save Settings", GRAD_BLUE_PURPLE, 48)
        save_btn.clicked.connect(self._save)
        layout.addWidget(save_btn)
        layout.addStretch()

        scroll.setWidget(inner)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

    def _save(self):
        QMessageBox.information(self, "Saved", "Settings saved!")

    def get_settings(self):
        result = {}
        for key, widget in self._settings.items():
            if isinstance(widget, QSpinBox):
                result[key] = widget.value()
            elif isinstance(widget, QCheckBox):
                result[key] = widget.isChecked()
        return result

# main window cuy


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("NewsScraperPro")
        self.resize(1200, 780)
        self.setMinimumSize(900, 600)
        self.scraped_data = []
        self.worker = None

        central = QWidget()
        self.setCentralWidget(central)
        central.setStyleSheet(f"background-color:{BG};")

        root = QHBoxLayout(central)
        root.setSpacing(0)
        root.setContentsMargins(0, 0, 0, 0)
        root.addWidget(self._build_sidebar())
        root.addWidget(self._build_pages())

    def _build_sidebar(self):
        sidebar = QFrame()
        sidebar.setFixedWidth(240)
        sidebar.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 {SURFACE},stop:1 #080d18);
                border-right:1px solid {BORDER};
            }}
        """)

        sl = QVBoxLayout(sidebar)
        sl.setContentsMargins(0, 0, 0, 0)
        sl.setSpacing(0)

        # logo
        logo = QFrame()
        logo.setFixedHeight(80)
        logo.setStyleSheet(f"border-bottom:1px solid {BORDER}; background:transparent;")
        ll = QHBoxLayout(logo)
        ll.setContentsMargins(20, 0, 20, 0)
        logo_icon = QLabel("🗃")
        logo_icon.setFixedSize(42, 42)
        logo_icon.setAlignment(Qt.AlignCenter)
        logo_icon.setStyleSheet(f"font-size:20px;background:{GRAD_BLUE_PURPLE};border-radius:11px;border:none;")
        logo_text = QVBoxLayout()
        logo_text.setSpacing(2)
        app_name = QLabel("NewsScraperPro")
        app_name.setStyleSheet(f"color:{TEXT};font-size:15px;font-weight:bold;background:transparent;border:none;")
        version = QLabel("v2.0.0")
        version.setStyleSheet(f"color:{MUTED};font-size:11px;background:transparent;border:none;")
        logo_text.addWidget(app_name)
        logo_text.addWidget(version)
        ll.addWidget(logo_icon)
        ll.addSpacing(10)
        ll.addLayout(logo_text)
        ll.addStretch()
        sl.addWidget(logo)

        # nav buttons
        nav_wrap = QWidget()
        nav_wrap.setStyleSheet("background:transparent;")
        nwl = QVBoxLayout(nav_wrap)
        nwl.setContentsMargins(8, 16, 8, 0)
        nwl.setSpacing(3)

        self.nav_btns = {}
        self._cur = 0
        for icon, label, idx in [
            ("🏠", "Scraper",  0),
            ("🗄", "Results",  1),
            ("📋", "Logs",     2),
            ("💾", "Export",   3),
            ("⚙️", "Settings", 4),
        ]:
            btn = QPushButton(f"  {icon}   {label}")
            btn.setFixedHeight(46)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda _, i=idx, b=btn: self._switch(i, b))
            nwl.addWidget(btn)
            self.nav_btns[idx] = btn

        nwl.addStretch()
        sl.addWidget(nav_wrap)

        footer = QFrame()
        footer.setFixedHeight(56)
        footer.setStyleSheet(f"border-top:1px solid {BORDER}; background:transparent;")
        fl = QHBoxLayout(footer)
        fl.setContentsMargins(20, 0, 20, 0)
        gh = QPushButton("  ⬡   GitHub")
        gh.setFixedHeight(36)
        gh.setCursor(Qt.PointingHandCursor)
        gh.setStyleSheet(f"QPushButton {{ background:transparent; color:{MUTED}; border:none; border-radius:8px; font-size:13px; text-align:left; }} QPushButton:hover {{ color:{TEXT}; background:{SURFACE2}; }}")
        fl.addWidget(gh)
        sl.addWidget(footer)

        for idx, btn in self.nav_btns.items():
            self._style_btn(btn, idx == 0)

        return sidebar

    def _style_btn(self, btn, active):
        if active:
            btn.setStyleSheet(f"QPushButton {{ background:{GRAD_BLUE_PURPLE}; color:white; border:none; border-radius:10px; font-size:14px; font-weight:bold; text-align:left; padding-left:14px; }}")
        else:
            btn.setStyleSheet(f"QPushButton {{ background:transparent; color:{MUTED}; border:none; border-radius:10px; font-size:14px; text-align:left; padding-left:14px; }} QPushButton:hover {{ background:{SURFACE2}; color:{TEXT}; }}")

    def _build_pages(self):
        self.pages = QStackedWidget()
        self.pages.setStyleSheet("background:transparent;")

        self.scraper_panel  = ScraperPanel()
        self.results_panel  = ResultsPanel()
        self.logs_panel     = LogsPanel()
        self.export_panel   = ExportPanel()
        self.settings_panel = SettingsPanel()

    
        self.scraper_panel.view_results_btn.clicked.connect(
            lambda: self._switch(1, self.nav_btns[1])
        )

    
        self.scraper_panel.start_signal.connect(self.start_scraping)
        self.scraper_panel.stop_signal.connect(self.stop_scraping)

        for panel in [self.scraper_panel, self.results_panel, self.logs_panel, self.export_panel, self.settings_panel]:
            self.pages.addWidget(panel)

        return self.pages

    def _switch(self, index, btn):
        for b in self.nav_btns.values():
            self._style_btn(b, False)
        self._style_btn(btn, True)
        self._cur = index
        self.pages.setCurrentIndex(index)
        if index == 3:
            self.export_panel.set_articles(self.scraped_data)

    def start_scraping(self, config):
        url          = config["url"]
        max_articles = config["max_articles"]

        settings = self.settings_panel.get_settings()
        request_delay_ms = settings.get("Request Delay (ms)", 1000)
        skip_duplicates  = settings.get("Skip Duplicates", True)
        timeout_sec      = settings.get("Page Load Timeout (sec)", 30)

        if config["handle_pagination"]:
            max_pages = config["max_pages"]
        else:
            max_pages = 1

        date_start = config["date_start"] if config["date_filter"] else None
        date_end   = config["date_end"]   if config["date_filter"] else None

        self.scraped_data = []
        self.worker = ScraperWorker(url, max_pages, max_articles)

        self.worker.request_delay = request_delay_ms / 1000.0
        self.worker.timeout = timeout_sec

        self.worker.progress_signal.connect(self.scraper_panel.set_progress)
        self.worker.result_signal.connect(lambda art: self._on_article(art, date_start, date_end, skip_duplicates))
        self.worker.log_signal.connect(self._on_log)
        self.worker.finished_signal.connect(self._on_done)
        self.worker.start()

        self.logs_panel.add_log("info", f"Scraping dimulai: {url}")
        self.logs_panel.add_log("info", f"Max pages: {max_pages} | Delay: {request_delay_ms}ms | Timeout: {timeout_sec}s")
        if config["date_filter"]:
            self.logs_panel.add_log("info", f"Date filter aktif: {date_start} s/d {date_end}")

    def stop_scraping(self):
        if self.worker and self.worker.isRunning():
            self.worker.stop()
            self.logs_panel.add_log("warning", "Scraping dihentikan oleh pengguna.")

    def _on_article(self, article, date_start, date_end, skip_duplicates):
        if date_start and date_end:
            from filter_date import filter_by_date
            if not filter_by_date(article, date_start, date_end):
                self.logs_panel.add_log("warning", f"Dilewati (diluar rentang tanggal): {article.get('judul', article.get('title', ''))[:50]}")
                return

        if skip_duplicates:
            urls_ada = [a.get("url", "") for a in self.scraped_data]
            if article.get("url", "") in urls_ada:
                return

        self.scraped_data.append(article)
        self.results_panel.load_articles(self.scraped_data)

    def _on_log(self, message):
        if not self.scraper_panel._adv_toggles["Enable Logging"].isChecked():
            return

        msg_lower = message.lower()
        if "error" in msg_lower or "gagal" in msg_lower:
            level = "error"
        elif "warning" in msg_lower or "peringatan" in msg_lower:
            level = "warning"
        elif "berhasil" in msg_lower or "selesai" in msg_lower or "✓" in message:
            level = "success"
        else:
            level = "info"

        settings = self.settings_panel.get_settings()
        if level == "error" and not settings.get("Save Error Logs", True):
            return

        self.logs_panel.add_log(level, message)

    def _on_done(self, total):
        filtered = len(self.scraped_data)
        if filtered < total:
            self.logs_panel.add_log("success", f"Selesai. {filtered} artikel lolos filter dari {total} yang ditemukan.")
        else:
            self.logs_panel.add_log("success", f"Selesai. {filtered} artikel berhasil diambil.")
        self.export_panel.set_articles(self.scraped_data)
        self.scraper_panel.on_scraping_done()

#main nya
def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setFont(QFont("Segoe UI", 10))

    palette = QPalette()
    palette.setColor(QPalette.Window,     QColor(BG))
    palette.setColor(QPalette.WindowText, QColor(TEXT))
    palette.setColor(QPalette.Base,       QColor(SURFACE))
    palette.setColor(QPalette.Text,       QColor(TEXT))
    app.setPalette(palette)

    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()