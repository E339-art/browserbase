"""Data pipeline example using browserbase.

Scrapes quotes, transforms the data, and saves it to both JSON and CSV.

Run with:
    python examples/data_pipeline.py
"""
import csv
import json
from pathlib import Path
from typing import List

from browserbase import Browser


def scrape_quotes(num_pages: int = 3) -> List[dict]:
    """Scrape quotes from multiple pages."""
    records: List[dict] = []

    with Browser() as browser:
        for page_num in range(1, num_pages + 1):
            url = f"https://quotes.toscrape.com/page/{page_num}/"
            print(f"Scraping page {page_num}: {url}")
            page = browser.open(url)

            data = page.extract(
                {
                    "quotes": [".quote .text"],
                    "authors": [".quote .author"],
                    "tags": [".quote .tags"],
                }
            )

            for quote, author, tags in zip(
                data["quotes"], data["authors"], data["tags"]
            ):
                records.append(
                    {
                        "quote": quote.strip('""\u201c\u201d'),
                        "author": author.strip(),
                        "tags": tags.strip(),
                        "source_page": page_num,
                    }
                )

    return records


def save_json(records: List[dict], path: str = "/tmp/quotes.json") -> None:
    Path(path).write_text(
        json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"Saved {len(records)} records to {path}")


def save_csv(records: List[dict], path: str = "/tmp/quotes.csv") -> None:
    if not records:
        return
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0].keys()))
        writer.writeheader()
        writer.writerows(records)
    print(f"Saved {len(records)} records to {path}")


def main() -> None:
    records = scrape_quotes(num_pages=3)
    print(f"\nTotal records collected: {len(records)}\n")

    save_json(records)
    save_csv(records)

    # Print a summary
    authors = {r["author"] for r in records}
    print(f"\nAuthors found ({len(authors)}):")
    for author in sorted(authors):
        count = sum(1 for r in records if r["author"] == author)
        print(f"  {author}: {count} quote(s)")


if __name__ == "__main__":
    main()
