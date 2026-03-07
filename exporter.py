import csv
import os
from datetime import datetime

from PyQt5.QtWidgets import QFileDialog, QMessageBox

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False


def export_to_csv(data, parent=None):

    if not data:
        return None

    default_name = f"berita_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

    path, _ = QFileDialog.getSaveFileName(
        parent,
        "Simpan sebagai CSV",
        default_name,
        "CSV Files (*.csv)"
    )

    if not path:
        return None
    if not path.endswith(".csv"):
        path += ".csv"

    try:
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=["judul", "tanggal", "isi", "url"])
            writer.writeheader()
            writer.writerows(data)

        QMessageBox.information(parent, "Berhasil", f"Data berhasil disimpan ke:\n{path}")
        return path

    except Exception as e:
        QMessageBox.critical(parent, "Gagal Export CSV", f"Error: {e}")
        return None


def export_to_excel(data, parent=None):

    if not data:
        return None

    if not PANDAS_AVAILABLE:
        QMessageBox.warning(
            parent,
            "Library Tidak Ada",
            "Pandas belum terinstall.\nSilakan jalankan: pip install pandas openpyxl"
        )
        return None

    default_name = f"berita_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"

    path, _ = QFileDialog.getSaveFileName(
        parent,
        "Simpan sebagai Excel",
        default_name,
        "Excel Files (*.xlsx)"
    )

    if not path:
        return None

    if not path.endswith(".xlsx"):
        path += ".xlsx"

    try:
        df = pd.DataFrame(data, columns=["judul", "tanggal", "isi", "url"])

        df.columns = ["Judul", "Tanggal", "Isi Berita", "URL"]

        with pd.ExcelWriter(path, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="Hasil Scraping")

            worksheet = writer.sheets["Hasil Scraping"]
            for col in worksheet.columns:
                max_len = max(len(str(cell.value or "")) for cell in col)
                max_len = min(max_len + 2, 80)  # batas max 80 karakter
                worksheet.column_dimensions[col[0].column_letter].width = max_len

        QMessageBox.information(parent, "Berhasil", f"Data berhasil disimpan ke:\n{path}")
        return path

    except Exception as e:
        QMessageBox.critical(parent, "Gagal Export Excel", f"Error: {e}")
        return None
