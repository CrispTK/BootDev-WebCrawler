
import asyncio
import sys

from crawl import crawl_site_async


# Parses CLI settings, runs the crawler, and prints a summary of its pages.
async def main() -> None:
    args = sys.argv[1:]

    if not args:
        print("no website provided")
        sys.exit(1)

    if len(args) > 3:
        print("too many arguments provided")
        sys.exit(1)

    base_url = args[0]
    try:
        max_concurrency = int(args[1]) if len(args) > 1 else 3
        max_pages = int(args[2]) if len(args) > 2 else 10
    except ValueError:
        print("max_concurrency and max_pages must be integers")
        sys.exit(1)

    if max_concurrency < 1 or max_pages < 1:
        print("max_concurrency and max_pages must be greater than zero")
        sys.exit(1)

    print(f"starting crawl of: {base_url}...")

    page_data = await crawl_site_async(
        base_url,
        max_concurrency,
        max_pages,
    )

    print(f"Found {len(page_data)} pages:")

    for page in page_data.values():
        print(f"- {page['url']}: {len(page['outgoing_links'])} outgoing links")


# Runs the CLI when this file is executed directly.
if __name__ == "__main__":
    asyncio.run(main())
