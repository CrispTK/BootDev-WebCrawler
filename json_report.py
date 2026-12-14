import json

def write_json_report(page_data: dict[str, dict], filename="report.json"):
    """
    Write crawled page data to a JSON report.

    Args:
    - page_data: dictionary mapping normalised URLs to page data dictionaries.
    - filename: output JSON filename (default being report.json)
    """
    sorted_urls = sorted(page_data.values(), key = lambda p: p["url"])
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(sorted_urls, file, indent=2)