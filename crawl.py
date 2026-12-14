from typing import TypedDict
from urllib.parse import urljoin, urlsplit

import requests
from bs4 import BeautifulSoup, Tag

import asyncio
import aiohttp


# Defines the information collected for each crawled page.
class PageData(TypedDict):
    url: str
    heading: str
    first_paragraph: str
    outgoing_links: list[str]
    image_urls: list[str]


# Normalizes a URL so equivalent paths can be deduplicated.
def normalize_url(url: str) -> str:
    parsed_url = urlsplit(url)
    full_path = f"{parsed_url.netloc}{parsed_url.path}"
    full_path = full_path.rstrip("/")
    return full_path.lower()


# Gets the first H1 heading, or the first H2 if there is no H1.
def get_heading_from_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    h_tag = soup.find("h1") or soup.find("h2")
    return h_tag.get_text(strip=True) if isinstance(h_tag, Tag) else ""


# Gets the first paragraph from main, or from the document if main is absent.
def get_first_paragraph_from_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")

    main_section = soup.find("main")
    if isinstance(main_section, Tag):
        first_p = main_section.find("p")
    else:
        first_p = soup.find("p")

    return first_p.get_text(strip=True) if isinstance(first_p, Tag) else ""


# Extracts links from HTML and resolves them against the page URL.
def get_urls_from_html(html: str, base_url: str) -> list[str]:
    urls = []
    soup = BeautifulSoup(html, "html.parser")
    anchors = soup.find_all("a")

    for anchor in anchors:
        if not isinstance(anchor, Tag):
            continue
        href = anchor.get("href")
        if isinstance(href, str) and href:
            try:
                absolute_url = urljoin(base_url, href)
                urls.append(absolute_url)
            except Exception as e:
                print(f"{str(e)}: {href}")

    return urls


# Extracts image sources from HTML and resolves them against the page URL.
def get_images_from_html(html: str, base_url: str) -> list[str]:
    image_urls = []
    soup = BeautifulSoup(html, "html.parser")
    images = soup.find_all("img")

    for img in images:
        if not isinstance(img, Tag):
            continue
        src = img.get("src")
        if isinstance(src, str) and src:
            try:
                absolute_url = urljoin(base_url, src)
                image_urls.append(absolute_url)
            except Exception as e:
                print(f"{str(e)}: {src}")

    return image_urls


# Collects the supported page fields from HTML.
def extract_page_data(html: str, page_url: str) -> PageData:
    return {
        "url": page_url,
        "heading": get_heading_from_html(html),
        "first_paragraph": get_first_paragraph_from_html(html),
        "outgoing_links": get_urls_from_html(html, page_url),
        "image_urls": get_images_from_html(html, page_url),
    }


# Manages the state and concurrent requests for a site crawl.
class AsyncCrawler():
    # Initializes crawler state and concurrency/page limits.
    def __init__(self, base_url: str, max_concurrency: int, max_pages: int):
        self.base_url = base_url
        self.base_domain = urlsplit(base_url).netloc
        self.page_data = {}
        self.visited = set()
        self.lock = asyncio.Lock()
        self.max_concurrency = max_concurrency
        self.semaphore = asyncio.Semaphore(max_concurrency)
        self.session = None
        self.max_pages = max_pages
        self.should_stop = False
        self.all_tasks = set()

    # Opens an HTTP session when entering the crawler context.
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self

    # Closes the HTTP session when leaving the crawler context.
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.session.close()

    # Atomically marks a URL visited unless it is duplicate or the page limit is reached.
    async def add_page_visit(self, normalized_url):
        async with self.lock:
            if self.should_stop:
                return False
            if normalized_url in self.visited:
                return False
            if len(self.visited) >= self.max_pages:
                self.should_stop = True
                print("Reached maximum number of pages to crawl.")
                return False
            self.visited.add(normalized_url)
            return True

    # Fetches a URL and verifies that the response contains HTML.
    async def get_html(self, url: str) -> str:
        try:
            async with self.session.get(url) as response:

                if response.status > 399:
                    raise Exception(f"got HTTP error: {response.status} {response.reason}")

                content_type = response.headers.get("content-type", "")
                if "text/html" not in content_type:
                    raise Exception(f"got non-HTML response: {content_type}")

                return await response.text()
        except aiohttp.ClientError as e:
            raise Exception(f"network error while fetching {url}: {e}")
    
    # Fetches a page, extracts its data, and schedules same-site links for crawling.
    async def crawl_page(
        self,
        base_url: str,
        current_url: str | None = None,
        page_data: dict[str, PageData] | None = None,
    ) -> dict[str, PageData]:
        current_task = asyncio.current_task()
        try:
            if current_url is None:
                current_url = base_url
            if page_data is None:
                page_data = {}

            current_url_obj = urlsplit(current_url)

            if current_url_obj.netloc != self.base_domain:
                return page_data

            normalized_url = normalize_url(current_url)

            is_new_page = await self.add_page_visit(normalized_url)

            if not is_new_page:
                return page_data

            print(f"crawling {current_url}")
            try:
                async with self.semaphore:
                    html = await self.get_html(current_url)
            except Exception as e:
                print(f"Failed to fetch {current_url}: {e}")
                return page_data

            if html is None:
                return page_data

            page_info = extract_page_data(html, current_url)
            async with self.lock:
                page_data[normalized_url] = page_info

            next_urls = page_info["outgoing_links"]

            tasks = []

            # When creating new tasks, add them to the all_tasks set
            for next_url in next_urls:
                child_task = asyncio.create_task(
                    self.crawl_page(base_url, next_url, page_data)
                )
                self.all_tasks.add(child_task)
                tasks.append(child_task)
            await asyncio.gather(*tasks)

            return page_data

        finally:
            if current_task is not None:
                self.all_tasks.discard(current_task)
    
    # Starts the crawl at the base URL and returns the collected page data.
    async def crawl(self):
        await self.crawl_page(self.base_url, self.base_url, self.page_data)
        return self.page_data


# Runs a crawl with the configured concurrency and page limits.
async def crawl_site_async(
    base_url: str,
    max_concurrency: int = 3,
    max_pages: int = 10,
) -> dict[str, PageData]:
    async with AsyncCrawler(
        base_url,
        max_concurrency=max_concurrency,
        max_pages=max_pages,
    ) as crawler:
        page_data = await crawler.crawl()

    return page_data