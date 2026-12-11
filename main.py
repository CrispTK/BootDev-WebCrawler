import sys
import requests
from urllib.parse import urlparse
from crawl import (
    normalize_url,
    extract_page_data
)

if len(sys.argv) < 2:
    print("no website provided")
    sys.exit(1)

elif len(sys.argv) > 2:
    print("too many arguments provided")
    sys.exit(1)

else:
    print(f"starting crawl of: {sys.argv[1]}")

def get_html(url: str):
    response = requests.get(url, headers={"User-Agent": "BootCrawler/1.0"})
    if response.status_code >= 400:
        raise requests.exceptions.HTTPError(f"Error: {response.status_code}")
    elif not response.headers.get("Content-Type", "").startswith("text/html"):
        raise requests.exceptions.RequestException("Invalid content type")

    return response.text

def crawl_page(base_url, current_url=None, page_data=None):

    if isinstance(base_url, str):
        base_url = urlparse(base_url)

    if current_url is None:
        current_url = base_url

    if isinstance(current_url, str):
        current_url = urlparse(current_url)

    if page_data is None:
        page_data = {}

    # Check if current_url is on the same domain as the base_url
    if current_url.hostname != base_url.hostname:
        return
    
    # Check if we've already crawled the current_url based on whether 
    # its normalised form is a key in the page_data dictionary
    normalized_url = normalize_url(current_url.geturl())
    if normalized_url in page_data:
        return
    
    # Get the HTML from the current_url
    # Add a print statement to watch the crawler in real time (?)
    current_html = get_html(current_url.geturl())
    print(f"Retrieving HTML from {current_url.geturl()}")

    # Pass the HTML and current_url to extract_page_data()
    # Add the result to the page_data dictionary using the normalized URL as the key
    extracted_page_data = extract_page_data(current_html, current_url)
    page_data[normalized_url] = extracted_page_data

    for link in extracted_page_data["outgoing_links"]:
        crawl_page(base_url, link, page_data)

crawl_page(sys.argv[1])