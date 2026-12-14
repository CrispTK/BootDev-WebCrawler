import asyncio
from contextlib import redirect_stdout
from io import StringIO
import unittest
from unittest.mock import patch
from crawl import (
    AsyncCrawler,
    crawl_site_async,
    normalize_url, 
    get_heading_from_html, 
    get_first_paragraph_from_html,
    get_urls_from_html,
    get_images_from_html,
    extract_page_data
)

class TestCrawl(unittest.TestCase):
    def test_normalize_url1(self):
        input_url = "https://www.boot.dev/blog/path/"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)

    def test_normalize_url2(self):
        input_url = "https://www.boot.dev/blog/path"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)
    
    def test_normalize_url3(self):
        input_url = "http://www.boot.dev/blog/path/"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)
    
    def test_normalize_url4(self):
        input_url = "http://www.boot.dev/blog/path"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)
    
    def test_get_heading_from_html_basic1(self):
        input_body = "<html><body><h1>Test Title</h1></body></html>"
        actual = get_heading_from_html(input_body)
        expected = "Test Title"
        self.assertEqual(actual, expected)

    def test_get_heading_from_html_basic2(self):
        input_body = """
        <html><head><title>Test Title</title></head></html>
        <body>Some interesting stuff to read.
        <h2>Second header title</h2></body>
        """
        actual = get_heading_from_html(input_body)
        expected = "Second header title"
        self.assertEqual(actual, expected)

    def test_get_heading_from_html_basic3(self):
        input_body = "<html><body><h1>Functionally the same title</h1></body></html>"
        actual = get_heading_from_html(input_body)
        expected = "Functionally the same title"
        self.assertEqual(actual, expected)

    def test_get_first_paragraph_from_html_main_priority1(self):
        input_body = """<html><body>
            <p>Outside paragraph.</p>
            <main>
                <p>Main paragraph.</p>
            </main>
        </body></html>"""
        actual = get_first_paragraph_from_html(input_body)
        expected = "Outside paragraph."
        self.assertEqual(actual, expected)

    def test_get_first_paragraph_from_html_main_priority2(self):
        input_body = """<html><body>
            <p>Was wondering what to add here...</p>
            <p>Haven't seen you in a while!</p>
            <p>How's the weather up there?</p>
        </body></html>"""
        actual = get_first_paragraph_from_html(input_body)
        expected = "Was wondering what to add here..."
        self.assertEqual(actual, expected)

    def test_get_first_paragraph_from_html_main_priority3(self):
        input_body = """<html><body>
            <p>Just another test</p>
        </body></html>"""
        actual = get_first_paragraph_from_html(input_body)
        expected = "Just another test"
        self.assertEqual(actual, expected)
    
    def test_get_urls_from_html_absolute1(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><a href="https://crawler-test.com"><span>Boot.dev</span></a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com"]
        self.assertEqual(actual, expected)

    def test_get_urls_from_html_absolute2(self):
        input_url = "https://boot.dev"
        input_body = """<html><body>
            <p>Was wondering what to add here...</p>
            <p>Haven't seen you in a while!</p>
            <p>Oh by the way, check this out! <a href="https://boot.dev">Boot.dev</a></p>
        </body></html>"""
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://boot.dev"]
        self.assertEqual(actual, expected)
    
    def test_get_urls_from_html_absolute3(self):
        input_url = "https://www.youtube.com"
        input_body = """
        <html><title>YouTube</title>
        <body><a href="https://www.youtube.com"><span>Youtube</span></a>
        </body></html>
        """
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://www.youtube.com"]
        self.assertEqual(actual, expected)

    def test_get_images_from_html_relative1(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><img src="/logo.png" alt="Logo"></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/logo.png"]
        self.assertEqual(actual, expected)
    
    def test_get_images_from_html_relative2(self):
        input_url = "https://boot.dev"
        input_body = '<html><body><img src="/logo.jpg" alt="Logo"></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://boot.dev/logo.jpg"]
        self.assertEqual(actual, expected)
    
    def test_get_images_from_html_relative3(self):
        input_url = "https://www.giffun.com"
        input_body = '<html><body><img src="/funny.gif" alt="Logo"></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://www.giffun.com/funny.gif"]
        self.assertEqual(actual, expected)

    def test_extract_page_data_basic(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <h1>Test Title</h1>
            <p>This is the first paragraph.</p>
            <a href="/link1">Link 1</a>
            <img src="/image1.jpg" alt="Image 1">
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Test Title",
            "first_paragraph": "This is the first paragraph.",
            "outgoing_links": ["https://crawler-test.com/link1"],
            "image_urls": ["https://crawler-test.com/image1.jpg"],
        }
        self.assertEqual(actual, expected)


class TestAsyncCrawler(unittest.IsolatedAsyncioTestCase):
    async def test_crawl_site_async_passes_settings_to_crawler(self):
        crawler_settings = {}

        class FakeCrawler:
            def __init__(self, base_url, max_concurrency, max_pages):
                crawler_settings.update(
                    base_url=base_url,
                    max_concurrency=max_concurrency,
                    max_pages=max_pages,
                )

            async def __aenter__(self):
                return self

            async def __aexit__(self, exc_type, exc_val, exc_tb):
                return None

            async def crawl(self):
                return {}

        with patch("crawl.AsyncCrawler", FakeCrawler):
            page_data = await crawl_site_async("https://example.com", 7, 75)

        self.assertEqual(page_data, {})
        self.assertEqual(
            crawler_settings,
            {
                "base_url": "https://example.com",
                "max_concurrency": 7,
                "max_pages": 75,
            },
        )

    async def test_add_page_visit_stops_at_max_pages(self):
        crawler = AsyncCrawler(
            "https://example.com",
            max_concurrency=2,
            max_pages=1,
        )
        self.assertTrue(await crawler.add_page_visit("example.com"))

        output = StringIO()
        with redirect_stdout(output):
            self.assertFalse(await crawler.add_page_visit("example.com/next"))
            self.assertFalse(await crawler.add_page_visit("example.com/another"))

        self.assertTrue(crawler.should_stop)
        self.assertEqual(len(crawler.visited), 1)
        self.assertEqual(
            output.getvalue(),
            "Reached maximum number of pages to crawl.\n",
        )

    async def test_crawl_waits_for_started_fetch_after_page_limit(self):
        fetch_started = asyncio.Event()
        release_fetch = asyncio.Event()
        limit_reached = asyncio.Event()

        class DelayedCrawler(AsyncCrawler):
            async def add_page_visit(self, normalized_url):
                result = await super().add_page_visit(normalized_url)
                if self.should_stop:
                    limit_reached.set()
                return result

            async def get_html(self, url):
                if url == self.base_url:
                    return (
                        '<a href="/first">first</a>'
                        '<a href="/second">second</a>'
                    )
                fetch_started.set()
                await release_fetch.wait()
                return "<html><body></body></html>"

        crawler = DelayedCrawler(
            "https://example.com",
            max_concurrency=2,
            max_pages=2,
        )
        crawl_task = asyncio.create_task(crawler.crawl())
        try:
            await asyncio.wait_for(fetch_started.wait(), timeout=1)
            await asyncio.wait_for(limit_reached.wait(), timeout=1)
            self.assertFalse(crawl_task.done())
        finally:
            release_fetch.set()

        await crawl_task
        self.assertEqual(len(crawler.page_data), 2)
        self.assertFalse(crawler.all_tasks)


if __name__ == "__main__":
    unittest.main()