from urllib.parse import urlsplit

def normalize_url(raw_url: str):
    split_url = urlsplit(raw_url)
    return f"{split_url.netloc}{split_url.path}"