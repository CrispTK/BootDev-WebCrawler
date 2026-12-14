# BootDev-WebCrawler
Building a web crawler in Python to help scrape things off the web.

Run the crawler with optional concurrency and page-limit arguments:

```bash
uv run main.py https://example.com [max_concurrency] [max_pages]
```

The defaults are `3` concurrent requests and `10` pages. For example, to allow
up to 100 pages:

```bash
uv run main.py https://example.com 10 100
```