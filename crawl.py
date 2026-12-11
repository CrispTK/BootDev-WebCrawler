from urllib.parse import urlsplit
from bs4 import BeautifulSoup, Tag

def normalize_url(raw_url: str):
    split_url = urlsplit(raw_url)
    return f"{split_url.netloc}{split_url.path}".rstrip("/")

def get_heading_from_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    h_tag = soup.find("h1")
    h2_tag = soup.find("h2")
    if isinstance(h_tag, Tag):
        return h_tag.get_text(strip=True)
    elif isinstance(h2_tag, Tag):
        return h2_tag.get_text(strip=True)
    else: 
        return ""

def get_first_paragraph_from_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    p_tag = soup.find("p")
    return p_tag.get_text(strip=True) if isinstance(p_tag, Tag) else ""

def get_urls_from_html(html, base_url):
    url_list = []
    soup = BeautifulSoup(html, "html.parser")
    for link in soup.find_all("a"):
        url_list.append(link.get("href"))
    return url_list

def get_images_from_html(html, base_url):
    url_list = []
    soup = BeautifulSoup(html, "html.parser")
    for image in soup.find_all("img"):
        url_list.append(f"{base_url}{image.get("src")}")
    return url_list