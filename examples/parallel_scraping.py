"""Parallel scraping example using browserbase.

Demonstrates how to scrape many pages concurrently with asyncio,
demonstrating real-world throughput improvements.

Run with:
    python examples/parallel_scraping.py
"""
import asyncio
import time
from typing import List

from browserbase import AsyncBrowser


URLS = [f"https://quotes.toscrape.com/page/{i}/" for i in range(1, 6)]


async def scrape_one(browser: AsyncBrowser, url: str, sem: asyncio.Semaphore) -> dict:
    """Scrape one URL with concurrency limiting via a semaphore."""
    async with sem:
        page = await browser.open(url)
        data = await page.extract(
            {
                "quotes": [".quote .text"],
                "authors": [".quote .author"],
            }
        )
        return {"url": url, **data}


async def scrape_parallel(urls: List[str], max_concurrent: int = 3) -> List[dict]:
    """Scrape all URLs in parallel, max *max_concurrent* at a time."""
    sem = asyncio.Semaphore(max_concurrent)
    async with AsyncBrowser() as browser:
        tasks = [scrape_one(browser, url, sem) for url in urls]
        return await asyncio.gather(*tasks)


def main() -> None:
    print(f"Scraping {len(URLS)} pages in parallel (max 3 concurrent) …\n")
    start = time.perf_counter()
    results = asyncio.run(scrape_parallel(URLS))
    elapsed = time.perf_counter() - start

    total = sum(len(r["quotes"]) for r in results)
    print(f"Collected {total} quotes from {len(results)} pages in {elapsed:.1f}s\n")

    for r in results:
        print(f"  {r['url']} — {len(r['quotes'])} quotes")


if __name__ == "__main__":
    main()
