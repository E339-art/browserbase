"""High-level Page wrappers around Playwright pages.

Both sync (``Page``) and async (``AsyncPage``) variants are provided.  They
expose a clean, chainable API on top of the underlying Playwright page object
and integrate with browserbase's extraction and stealth utilities.
"""
from __future__ import annotations

import time
from typing import Any, Dict, List, Optional, Union

from .exceptions import ExtractionError, NavigationError, TimeoutError
from .extract import _extractor
from .types import ExtractSchema, WaitCondition


class Page:
    """Synchronous high-level page wrapper.

    Wraps a Playwright ``sync_api.Page`` and adds convenience methods for
    common automation tasks.
    """

    def __init__(self, pw_page: Any) -> None:
        self._page = pw_page

    # ------------------------------------------------------------------
    # Navigation
    # ------------------------------------------------------------------

    def goto(
        self,
        url: str,
        *,
        wait_until: WaitCondition = "load",
        timeout: int = 30_000,
    ) -> "Page":
        """Navigate to *url* and return ``self`` for chaining."""
        try:
            self._page.goto(url, wait_until=wait_until, timeout=timeout)
        except Exception as exc:
            raise NavigationError(f"Failed to navigate to {url!r}: {exc}") from exc
        return self

    def reload(self, *, wait_until: WaitCondition = "load") -> "Page":
        """Reload the current page."""
        self._page.reload(wait_until=wait_until)
        return self

    def go_back(self) -> "Page":
        """Navigate back in history."""
        self._page.go_back()
        return self

    def go_forward(self) -> "Page":
        """Navigate forward in history."""
        self._page.go_forward()
        return self

    # ------------------------------------------------------------------
    # Interaction
    # ------------------------------------------------------------------

    def click(self, selector: str, *, timeout: int = 10_000) -> "Page":
        """Click the element matching *selector*."""
        self._page.click(selector, timeout=timeout)
        return self

    def fill(self, selector: str, value: str, *, timeout: int = 10_000) -> "Page":
        """Clear and fill the input matching *selector* with *value*."""
        self._page.fill(selector, value, timeout=timeout)
        return self

    def type(
        self, selector: str, text: str, *, delay: int = 50, timeout: int = 10_000
    ) -> "Page":
        """Type *text* character-by-character into *selector* (more human-like)."""
        self._page.type(selector, text, delay=delay, timeout=timeout)
        return self

    def press(self, selector: str, key: str) -> "Page":
        """Press a keyboard key while *selector* is focused."""
        self._page.press(selector, key)
        return self

    def select(self, selector: str, value: str) -> "Page":
        """Select an option in a ``<select>`` element."""
        self._page.select_option(selector, value)
        return self

    def check(self, selector: str) -> "Page":
        """Check a checkbox."""
        self._page.check(selector)
        return self

    def uncheck(self, selector: str) -> "Page":
        """Uncheck a checkbox."""
        self._page.uncheck(selector)
        return self

    def hover(self, selector: str) -> "Page":
        """Hover over *selector*."""
        self._page.hover(selector)
        return self

    def scroll(self, x: int = 0, y: int = 500) -> "Page":
        """Scroll the page by *(x, y)* pixels."""
        self._page.evaluate(f"window.scrollBy({x}, {y})")
        return self

    def scroll_to_bottom(self) -> "Page":
        """Scroll to the bottom of the page."""
        self._page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        return self

    # ------------------------------------------------------------------
    # Waiting
    # ------------------------------------------------------------------

    def wait(self, selector: str, *, timeout: int = 30_000) -> "Page":
        """Wait for *selector* to appear in the DOM."""
        self._page.wait_for_selector(selector, timeout=timeout)
        return self

    def wait_for_url(self, url: str, *, timeout: int = 30_000) -> "Page":
        """Wait until the page URL matches *url* (string or regex)."""
        self._page.wait_for_url(url, timeout=timeout)
        return self

    def sleep(self, seconds: float) -> "Page":
        """Pause execution for *seconds* seconds."""
        time.sleep(seconds)
        return self

    # ------------------------------------------------------------------
    # Extraction
    # ------------------------------------------------------------------

    def extract(self, schema: ExtractSchema) -> Dict[str, Any]:
        """Extract structured data using a schema dict.

        See :mod:`browserbase.extract` for schema syntax.
        """
        return _extractor.extract_sync(self._page, schema)

    def text(self, selector: str) -> Optional[str]:
        """Return inner text of the first element matching *selector*."""
        el = self._page.query_selector(selector)
        return el.inner_text() if el else None

    def attr(self, selector: str, attribute: str) -> Optional[str]:
        """Return the *attribute* value of the first element matching *selector*."""
        el = self._page.query_selector(selector)
        return el.get_attribute(attribute) if el else None

    def texts(self, selector: str) -> List[str]:
        """Return inner text of ALL elements matching *selector*."""
        return [el.inner_text() for el in self._page.query_selector_all(selector)]

    def attrs(self, selector: str, attribute: str) -> List[str]:
        """Return *attribute* values of ALL elements matching *selector*."""
        results = []
        for el in self._page.query_selector_all(selector):
            val = el.get_attribute(attribute)
            if val is not None:
                results.append(val)
        return results

    # ------------------------------------------------------------------
    # Page info
    # ------------------------------------------------------------------

    @property
    def url(self) -> str:
        """Current page URL."""
        return self._page.url

    @property
    def title(self) -> str:
        """Current page title."""
        return self._page.title()

    @property
    def html(self) -> str:
        """Full page HTML source."""
        return self._page.content()

    # ------------------------------------------------------------------
    # Screenshots & PDFs
    # ------------------------------------------------------------------

    def screenshot(self, path: Optional[str] = None, **kwargs: Any) -> bytes:
        """Take a screenshot. Pass *path* to save to disk."""
        return self._page.screenshot(path=path, **kwargs)

    def pdf(self, path: Optional[str] = None, **kwargs: Any) -> bytes:
        """Save the page as a PDF (Chromium only)."""
        return self._page.pdf(path=path, **kwargs)

    # ------------------------------------------------------------------
    # JavaScript
    # ------------------------------------------------------------------

    def evaluate(self, expression: str, *args: Any) -> Any:
        """Evaluate a JavaScript expression and return the result."""
        return self._page.evaluate(expression, *args)

    # ------------------------------------------------------------------
    # Raw access
    # ------------------------------------------------------------------

    @property
    def raw(self) -> Any:
        """Access the underlying Playwright page directly."""
        return self._page

    def __repr__(self) -> str:
        return f"Page(url={self.url!r})"


# ---------------------------------------------------------------------------
# Async variant
# ---------------------------------------------------------------------------


class AsyncPage:
    """Asynchronous high-level page wrapper.

    Mirrors :class:`Page` but all methods are coroutines.
    """

    def __init__(self, pw_page: Any) -> None:
        self._page = pw_page

    # Navigation ---------------------------------------------------------------

    async def goto(
        self,
        url: str,
        *,
        wait_until: WaitCondition = "load",
        timeout: int = 30_000,
    ) -> "AsyncPage":
        try:
            await self._page.goto(url, wait_until=wait_until, timeout=timeout)
        except Exception as exc:
            raise NavigationError(f"Failed to navigate to {url!r}: {exc}") from exc
        return self

    async def reload(self, *, wait_until: WaitCondition = "load") -> "AsyncPage":
        await self._page.reload(wait_until=wait_until)
        return self

    async def go_back(self) -> "AsyncPage":
        await self._page.go_back()
        return self

    async def go_forward(self) -> "AsyncPage":
        await self._page.go_forward()
        return self

    # Interaction --------------------------------------------------------------

    async def click(self, selector: str, *, timeout: int = 10_000) -> "AsyncPage":
        await self._page.click(selector, timeout=timeout)
        return self

    async def fill(
        self, selector: str, value: str, *, timeout: int = 10_000
    ) -> "AsyncPage":
        await self._page.fill(selector, value, timeout=timeout)
        return self

    async def type(
        self, selector: str, text: str, *, delay: int = 50, timeout: int = 10_000
    ) -> "AsyncPage":
        await self._page.type(selector, text, delay=delay, timeout=timeout)
        return self

    async def press(self, selector: str, key: str) -> "AsyncPage":
        await self._page.press(selector, key)
        return self

    async def select(self, selector: str, value: str) -> "AsyncPage":
        await self._page.select_option(selector, value)
        return self

    async def check(self, selector: str) -> "AsyncPage":
        await self._page.check(selector)
        return self

    async def uncheck(self, selector: str) -> "AsyncPage":
        await self._page.uncheck(selector)
        return self

    async def hover(self, selector: str) -> "AsyncPage":
        await self._page.hover(selector)
        return self

    async def scroll(self, x: int = 0, y: int = 500) -> "AsyncPage":
        await self._page.evaluate(f"window.scrollBy({x}, {y})")
        return self

    async def scroll_to_bottom(self) -> "AsyncPage":
        await self._page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        return self

    # Waiting ------------------------------------------------------------------

    async def wait(self, selector: str, *, timeout: int = 30_000) -> "AsyncPage":
        await self._page.wait_for_selector(selector, timeout=timeout)
        return self

    async def wait_for_url(self, url: str, *, timeout: int = 30_000) -> "AsyncPage":
        await self._page.wait_for_url(url, timeout=timeout)
        return self

    async def sleep(self, seconds: float) -> "AsyncPage":
        import asyncio

        await asyncio.sleep(seconds)
        return self

    # Extraction ---------------------------------------------------------------

    async def extract(self, schema: ExtractSchema) -> Dict[str, Any]:
        """Extract structured data using a schema dict."""
        return await _extractor.extract_async(self._page, schema)

    async def text(self, selector: str) -> Optional[str]:
        el = await self._page.query_selector(selector)
        return await el.inner_text() if el else None

    async def attr(self, selector: str, attribute: str) -> Optional[str]:
        el = await self._page.query_selector(selector)
        return await el.get_attribute(attribute) if el else None

    async def texts(self, selector: str) -> List[str]:
        return [
            await el.inner_text()
            for el in await self._page.query_selector_all(selector)
        ]

    async def attrs(self, selector: str, attribute: str) -> List[str]:
        results = []
        for el in await self._page.query_selector_all(selector):
            val = await el.get_attribute(attribute)
            if val is not None:
                results.append(val)
        return results

    # Page info ----------------------------------------------------------------

    @property
    def url(self) -> str:
        return self._page.url

    async def get_title(self) -> str:
        return await self._page.title()

    async def get_html(self) -> str:
        return await self._page.content()

    # Screenshots & PDFs -------------------------------------------------------

    async def screenshot(self, path: Optional[str] = None, **kwargs: Any) -> bytes:
        return await self._page.screenshot(path=path, **kwargs)

    async def pdf(self, path: Optional[str] = None, **kwargs: Any) -> bytes:
        return await self._page.pdf(path=path, **kwargs)

    # JavaScript ---------------------------------------------------------------

    async def evaluate(self, expression: str, *args: Any) -> Any:
        return await self._page.evaluate(expression, *args)

    @property
    def raw(self) -> Any:
        return self._page

    def __repr__(self) -> str:
        return f"AsyncPage(url={self.url!r})"
