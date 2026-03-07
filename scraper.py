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
