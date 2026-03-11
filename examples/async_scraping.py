"""Async scraping example using browserbase.

Demonstrates using AsyncBrowser to scrape pages concurrently.
Run with:
    python examples/async_scraping.py
"""
import asyncio
from browserbase import AsyncBrowser


async def scrape_page(browser: AsyncBrowser, url: str) -> dict:
    """Scrape a single page and return extracted data."""
    page = await browser.open(url)
    data = await page.extract(
        {
            "title": "h1",
            "quotes": [".quote .text"],
            "authors": [".quote .author"],
        }
    )
    data["url"] = page.url
    return data


async def scrape_all_pages() -> None:
    """Scrape multiple pages of quotes concurrently."""
    urls = [
        "https://quotes.toscrape.com/page/1/",
        "https://quotes.toscrape.com/page/2/",
        "https://quotes.toscrape.com/page/3/",
    ]

    async with AsyncBrowser() as browser:
        print(f"Scraping {len(urls)} pages concurrently …")
        tasks = [scrape_page(browser, url) for url in urls]
        results = await asyncio.gather(*tasks)

    total_quotes = sum(len(r["quotes"]) for r in results)
    print(f"\nCollected {total_quotes} quotes from {len(results)} pages:\n")
    for result in results:
        print(f"  Page: {result['url']}")
        for quote, author in zip(result["quotes"], result["authors"]):
            print(f"    {author}: {quote[:60]}…")
        print()


if __name__ == "__main__":
    asyncio.run(scrape_all_pages())
