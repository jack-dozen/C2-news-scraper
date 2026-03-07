from datetime import datetime
import logging

logger = logging.getLogger(__name__)


def filter_by_date(article, start_date_str, end_date_str):
    tanggal_str = article.get("tanggal", "")

    if not tanggal_str or tanggal_str == "Tidak diketahui":
        logger.debug(f"Artikel dilewati (tanggal kosong): {article.get('judul', '')[:40]}")
        return False

    tanggal_artikel = _parse_date(tanggal_str)
    if tanggal_artikel is None:
        logger.debug(f"Tidak bisa parse tanggal '{tanggal_str}' untuk: {article.get('judul', '')[:40]}")
        return False

    start = _parse_date(start_date_str)
    end   = _parse_date(end_date_str)

    if start is None or end is None:
        return True

    if start > end:
        start, end = end, start

    in_range = start <= tanggal_artikel <= end
    logger.debug(
        f"Filter: {tanggal_artikel.date()} | rentang {start.date()} s/d {end.date()} | {'✓' if in_range else '✗'}"
    )
    return in_range


def filter_list_by_date(articles, start_date_str, end_date_str):

    hasil = [a for a in articles if filter_by_date(a, start_date_str, end_date_str)]
    logger.info(f"Filter tanggal: {len(hasil)}/{len(articles)} artikel lolos")
    return hasil


def _parse_date(date_str):

    if not date_str:
        return None

    date_str = date_str.strip()

    formats = [
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%dT%H:%M:%S%z",
        "%d %B %Y",
        "%B %d, %Y",
    ]

    for fmt in formats:
        try:
            return datetime.strptime(date_str[:len(fmt)], fmt)
        except (ValueError, TypeError):
            continue

    return None
