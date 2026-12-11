import unittest
from crawl import normalize_url, get_heading_from_html, get_first_paragraph_from_html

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

if __name__ == "__main__":
    unittest.main()