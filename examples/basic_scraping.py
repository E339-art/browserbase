"""Basic scraping example using browserbase.

Scrapes quotes from https://quotes.toscrape.com (a safe scraping sandbox).
Run with:
    python examples/basic_scraping.py
"""
from browserbase import Browser


def main() -> None:
    with Browser() as browser:
        print("Opening quotes.toscrape.com …")
        page = browser.open("https://quotes.toscrape.com")

        # Extract structured data with a schema
        data = page.extract(
            {
                "quotes": [".quote .text"],
                "authors": [".quote .author"],
                "tags": [".quote .tags .tag"],
            }
        )

        print(f"\nFound {len(data['quotes'])} quotes:\n")
        for quote, author in zip(data["quotes"], data["authors"]):
            print(f"  {quote}")
            print(f"  — {author}\n")

        # Take a screenshot
        page.screenshot(path="/tmp/quotes.png")
        print("Screenshot saved to /tmp/quotes.png")


if __name__ == "__main__":
    main()
