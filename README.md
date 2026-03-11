<div align="center">

# 🌐 browserbase

**The Python browser automation library that doesn't get in your way.**

[![PyPI version](https://img.shields.io/pypi/v/browserbase.svg?color=blue)](https://pypi.org/project/browserbase/)
[![Python versions](https://img.shields.io/pypi/pyversions/browserbase.svg)](https://pypi.org/project/browserbase/)
[![CI](https://github.com/E339-art/browserbase/actions/workflows/ci.yml/badge.svg)](https://github.com/E339-art/browserbase/actions)
[![Coverage](https://img.shields.io/codecov/c/github/E339-art/browserbase)](https://codecov.io/gh/E339-art/browserbase)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Downloads](https://img.shields.io/pypi/dm/browserbase)](https://pypi.org/project/browserbase/)

```python
from browserbase import Browser

with Browser() as browser:
    page = browser.open("https://news.ycombinator.com")
    stories = page.extract({
        "titles": [".titleline > a"],
        "points": [".score | int"],
    })
    print(stories)
```

</div>

---

## Why browserbase?

Browser automation in Python should feel like writing Python — not like fighting an API. **browserbase** wraps [Playwright](https://playwright.dev/python/) with a clean, chainable interface, built-in anti-detection, persistent sessions, and a powerful schema-based data extractor.

| Feature | Playwright | Selenium | **browserbase** |
|---|---|---|---|
| Clean chainable API | ❌ | ❌ | ✅ |
| Built-in anti-detection | ❌ | ❌ | ✅ |
| Schema-based data extraction | ❌ | ❌ | ✅ |
| Persistent sessions | Manual | Manual | ✅ |
| Sync **and** async | ✅ | ✅ | ✅ |
| Type hints throughout | Partial | ❌ | ✅ |

---

## Installation

```bash
pip install browserbase
playwright install chromium   # one-time browser download
```

> **Requires** Python 3.9+ and Playwright 1.40+.

---

## Quick Start

### Scrape a page in 5 lines

```python
from browserbase import Browser

with Browser() as browser:
    page = browser.open("https://quotes.toscrape.com")
    quotes = page.extract({"quotes": [".quote .text"], "authors": [".quote .author"]})
    print(quotes)
# {'quotes': ['"The world as we have created it …"', ...], 'authors': ['Albert Einstein', ...]}
```

### Async scraping

```python
import asyncio
from browserbase import AsyncBrowser

async def main():
    async with AsyncBrowser() as browser:
        page = await browser.open("https://quotes.toscrape.com")
        data = await page.extract({
            "quotes": [".quote .text"],
            "authors": [".quote .author"],
        })
        print(data)

asyncio.run(main())
```

### Fill a form and click

```python
with Browser(headless=False) as browser:
    page = browser.open("https://example.com/login")
    (page
        .fill("#email", "user@example.com")
        .fill("#password", "s3cr3t")
        .click("button[type=submit]")
        .wait(".dashboard"))
    print("Logged in:", page.url)
```

### Persist login sessions

```python
# First run — logs in and saves cookies
with Browser(session="my-account") as browser:
    page = browser.open("https://example.com/login")
    page.fill("#email", "user@example.com").fill("#password", "s3cr3t")
    page.click("button[type=submit]").wait(".dashboard")

# All subsequent runs — already logged in!
with Browser(session="my-account") as browser:
    page = browser.open("https://example.com/dashboard")
    # cookies were restored automatically
```

---

## Data Extraction Schema

The `.extract()` method accepts a schema dict where keys are output field names and values are selector expressions.

| Expression | Result |
|---|---|
| `"h1"` | Text of first `<h1>` |
| `["a"]` | Text of **all** `<a>` elements (returns list) |
| `"img@src"` | `src` attribute of first `<img>` |
| `["a@href"]` | `href` of **all** `<a>` elements |
| `".price \| float"` | Text of `.price` converted to `float` |
| `".count \| int"` | Text converted to `int` (strips non-numeric chars) |

```python
data = page.extract({
    "title":       "h1",
    "price":       ".product-price | float",
    "image_url":   "img.hero@src",
    "all_links":   ["a@href"],
    "rating":      ".stars@data-rating | int",
})
```

---

## API Reference

### `Browser` / `AsyncBrowser`

```python
Browser(
    browser="chromium",   # "chromium" | "firefox" | "webkit"
    headless=True,        # bool
    stealth=True,         # enable anti-detection patches
    proxy=None,           # {"server": "http://...", "username": "...", "password": "..."}
    user_agent=None,      # override user-agent string
    viewport=None,        # {"width": 1280, "height": 800}
    locale="en-US",       # browser locale
    timezone="America/New_York",
    session=None,         # session name for cookie persistence
)
```

| Method | Description |
|---|---|
| `browser.open(url)` | Open URL in a new tab → `Page` |
| `browser.new_page()` | Open blank tab → `Page` |
| `browser.set_cookies(list)` | Add cookies to context |
| `browser.get_cookies()` | Return all cookies |
| `browser.clear_cookies()` | Clear all cookies |

### `Page` / `AsyncPage`

**Navigation**

| Method | Description |
|---|---|
| `page.goto(url)` | Navigate to URL |
| `page.reload()` | Reload current page |
| `page.go_back()` / `go_forward()` | History navigation |

**Interaction** (all chainable)

| Method | Description |
|---|---|
| `page.click(selector)` | Click element |
| `page.fill(selector, value)` | Clear and fill input |
| `page.type(selector, text)` | Type character-by-character |
| `page.press(selector, key)` | Press key on element |
| `page.select(selector, value)` | Select `<select>` option |
| `page.check(selector)` | Check checkbox |
| `page.scroll(x, y)` | Scroll by pixels |
| `page.scroll_to_bottom()` | Scroll to page bottom |
| `page.hover(selector)` | Mouse hover |

**Waiting**

| Method | Description |
|---|---|
| `page.wait(selector)` | Wait for element to appear |
| `page.wait_for_url(url)` | Wait for URL to match |
| `page.sleep(seconds)` | Pause execution |

**Extraction**

| Method | Description |
|---|---|
| `page.extract(schema)` | Extract structured data via schema |
| `page.text(selector)` | Get text of first match |
| `page.texts(selector)` | Get text of all matches |
| `page.attr(selector, attr)` | Get attribute of first match |
| `page.attrs(selector, attr)` | Get attribute of all matches |

**Other**

| Method | Description |
|---|---|
| `page.screenshot(path)` | Take screenshot |
| `page.pdf(path)` | Save as PDF (Chromium only) |
| `page.evaluate(js)` | Execute JavaScript |
| `page.html` | Full page HTML |
| `page.url` | Current URL |
| `page.title` | Page title |
| `page.raw` | Underlying Playwright page |

### Sessions

```python
from browserbase import list_sessions, delete_session

# List all saved sessions
print(list_sessions())        # ['my-account', 'dev-login']

# Delete a session
delete_session("my-account")
```

---

## Anti-Detection

When `stealth=True` (the default), browserbase automatically:

- Sets a realistic randomized user-agent
- Patches `navigator.webdriver` to `undefined`
- Spoofs `navigator.plugins` with real plugin data
- Fixes `navigator.languages` to `['en-US', 'en']`
- Injects a `window.chrome` runtime stub
- Patches the WebGL vendor/renderer strings
- Overrides the Permissions API

---

## Examples

The `examples/` directory contains ready-to-run scripts:

| Example | Description |
|---|---|
| [`basic_scraping.py`](examples/basic_scraping.py) | Simple page scraping with `.extract()` |
| [`async_scraping.py`](examples/async_scraping.py) | Async scraping with `AsyncBrowser` |
| [`form_automation.py`](examples/form_automation.py) | Form filling, clicking, and navigation |
| [`session_management.py`](examples/session_management.py) | Persistent login sessions |
| [`parallel_scraping.py`](examples/parallel_scraping.py) | Scrape multiple URLs concurrently |
| [`data_pipeline.py`](examples/data_pipeline.py) | Extract, transform, and save to JSON/CSV |

---

## Contributing

Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

```bash
git clone https://github.com/E339-art/browserbase
cd browserbase
pip install -e ".[dev]"
playwright install chromium
pytest
```

---

## License

MIT — see [LICENSE](LICENSE).
