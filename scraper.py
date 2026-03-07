import requests
from bs4 import BeautifulSoup
from datetime import datetime
import logging
import time
from urllib.parse import urljoin, urlparse

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

def get_article_links(base_url, max_pages=3):
    all_links = []

    for page_num in range(1, max_pages + 1):
        if page_num == 1:
            url = base_url
        else:
            if "?" in base_url:
                url = base_url + "&page=" + str(page_num)
            else:
                url = base_url + "?page=" + str(page_num)

        logger.info("Mengambil link dari halaman " + str(page_num) + ": " + url)

        try:
            response = requests.get(url, headers=HEADERS, timeout=15)
        except Exception as e:
            logger.warning("Gagal akses halaman " + str(page_num) + ": " + str(e))
            break

        soup = BeautifulSoup(response.text, "html.parser")

        found_on_page = 0
        semua_tag_a = soup.find_all("a")

        for tag in semua_tag_a:
            href_nya = tag.get("href")

            if href_nya != None:
                full_url = _normalize_url(href_nya, base_url)

                if full_url != None:
                    if _is_likely_article(full_url, base_url) == True:
                        if full_url not in all_links:
                            all_links.append(full_url)
                            found_on_page = found_on_page + 1

        logger.info("  -> Ditemukan " + str(found_on_page) + " link baru di halaman " + str(page_num))

        if found_on_page == 0:
            logger.info("Tidak ada link baru, berhenti.")
            break

        time.sleep(1)

    logger.info("Total link artikel ditemukan: " + str(len(all_links)))
    return all_links


def scrape_article(url):
    logger.info("Scraping artikel: " + url)

    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
    except Exception as e:
        logger.error("Gagal mengakses artikel " + url + ": " + str(e))
        return None

    soup = BeautifulSoup(response.text, "html.parser")

    judul_artikel = _extract_title(soup)
    tanggal_artikel = _extract_date(soup)
    isi_artikel = _extract_body(soup)

    if judul_artikel == "" or isi_artikel == "":
        logger.warning("Data kosong untuk: " + url)
        return None

    if len(isi_artikel) > 500:
        isi_artikel = isi_artikel[:500] + "..."

    data_berita = {
        "judul": judul_artikel,
        "tanggal": tanggal_artikel,
        "isi": isi_artikel,
        "url": url
    }

    return data_berita


def _normalize_url(href, base_url):
    if href == None or href == "":
        return None

    if href.startswith("#") or href.startswith("javascript:") or href.startswith("mailto:"):
        return None

    full = urljoin(base_url, href)

    if "http" not in full:
        return None

    return full


def _is_likely_article(url, base_url):
    domain_utama = urlparse(base_url).netloc
    if domain_utama not in url:
        return False

    skip_keywords = [
        "/tag/", "/tags/", "/category/", "/kategori/",
        "/author/", "/penulis/", "/page/", "/search",
        "/login", "/register", "/about", "/contact",
        ".jpg", ".png", ".gif", ".pdf", ".zip"
    ]

    url_kecil = url.lower()
    for kata in skip_keywords:
        if kata in url_kecil:
            return False

    has_year = False
    if "/202" in url or "/201" in url:
        has_year = True

    path_nya = urlparse(url).path
    pecah_slash = path_nya.split("/")
    long_slug = False
    if len(pecah_slash) >= 4:
        long_slug = True

    if has_year == True or long_slug == True:
        return True
    else:
        return False


def _extract_title(soup):
    h1 = soup.find("h1")
    if h1 != None:
        teks_h1 = h1.get_text()
        if teks_h1 != "":
            return teks_h1.strip()

    og_title = soup.find("meta", property="og:title")
    if og_title != None:
        return og_title.get("content").strip()

    if soup.title != None:
        return soup.title.get_text().strip()

    return ""


def _extract_date(soup):
    meta_date = soup.find("meta", property="article:published_time")
    if meta_date != None:
        return _parse_date_string(meta_date.get("content"))

    time_tag = soup.find("time")
    if time_tag != None:
        if time_tag.get("datetime") != None:
            return _parse_date_string(time_tag.get("datetime"))
        else:
            return _parse_date_string(time_tag.get_text())

    class_tanggal = ["date", "published-date", "post-date", "tanggal", "detail__date", "date-time", "text-cnn_grey text-sm mb-4"
                     "read__time", "text-secondary font-weight-normal"]

    for nama_class in class_tanggal:
        tag_tanggal = soup.find(["span", "div", "p"], class_=nama_class)
        if tag_tanggal != None:
            teks_tanggal = tag_tanggal.get_text().strip()
            if teks_tanggal != "":
                return teks_tanggal # Langsung kembalikan teksnya apa adanya

    return "Tanggal tidak ditemukan"


def _parse_date_string(date_str):
    if date_str == None:
        return "Tidak diketahui"

    date_str = date_str.strip()

    # Kalau formatnya mesin banget kayak "2024-03-01T08:00:00Z" (ada huruf T di tengah)
    # Kita potong 10 huruf depannya aja biar dapet "2024-03-01"
    if "T" in date_str and len(date_str) > 10:
        return date_str[:10]

    # Kalau formatnya teks biasa (misal: "Senin, 12 Agustus 2024"), biarkan saja apa adanya
    return date_str


def _extract_body(soup):
    tag_sampah = ["script", "style", "nav", "header", "footer", "aside", "iframe"]
    for nama_tag in tag_sampah:
        semua_tag = soup.find_all(nama_tag)
        for tag in semua_tag:
            tag.decompose()

    class_artikel = ["article-body", "content-body", "post-content", "entry-content", "detail-content"]

    container_berita = soup.find("article")

    if container_berita == None:
        for nama_class in class_artikel:
            container_berita = soup.find("div", class_=nama_class)
            if container_berita != None:
                break

    isi_teks = ""

    if container_berita != None:
        semua_p = container_berita.find_all("p")
        for p in semua_p:
            teks = p.get_text().strip()
            if len(teks) > 0:
                isi_teks = isi_teks + teks + "\n"

        if len(isi_teks) > 100:
            return isi_teks.strip()

    isi_teks_cadangan = ""
    semua_p_halaman = soup.find_all("p")
    for p in semua_p_halaman:
        teks = p.get_text().strip()
        if len(teks) > 40:
            isi_teks_cadangan = isi_teks_cadangan + teks + "\n"

    return isi_teks_cadangan.strip()
