"""Core Browser classes — sync and async.

Both classes are context managers that manage the full Playwright lifecycle
(playwright → browser → browser context → pages).

Quick start
-----------
Synchronous::

    from browserbase import Browser

    with Browser() as browser:
        page = browser.open("https://example.com")
        print(page.text("h1"))

Asynchronous::

    import asyncio
    from browserbase import AsyncBrowser

    async def main():
        async with AsyncBrowser() as browser:
            page = await browser.open("https://example.com")
            print(await page.text("h1"))

    asyncio.run(main())
"""
from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional, TYPE_CHECKING

from .exceptions import BrowserNotStartedError
from .page import AsyncPage, Page
from .session import Session
from .stealth import apply_stealth_async, apply_stealth_sync, random_user_agent
from .types import Cookie, Headers, ProxyConfig, ViewportSize

BrowserType = Literal["chromium", "firefox", "webkit"]


class Browser:
    """Synchronous browser controller.

    Parameters
    ----------
    browser:
        Browser engine to use. One of ``"chromium"`` (default), ``"firefox"``,
        or ``"webkit"``.
    headless:
        Run without a visible window. Defaults to ``True``.
    stealth:
        Apply anti-detection patches. Defaults to ``True``.
    proxy:
        Proxy configuration, e.g.
        ``{"server": "http://proxy.example.com:8080"}``.
    user_agent:
        Custom user-agent string. When *stealth* is enabled a random realistic
        user-agent is used by default.
    viewport:
        Viewport size, e.g. ``{"width": 1280, "height": 800}``.
    locale:
        Browser locale, e.g. ``"en-US"``.
    timezone:
        Timezone ID, e.g. ``"America/New_York"``.
    session:
        Session name.  When provided, cookies are persisted across runs.
    extra_args:
        Additional Playwright ``launch()`` arguments.
    """

    def __init__(
        self,
        browser: BrowserType = "chromium",
        *,
        headless: bool = True,
        stealth: bool = True,
        proxy: Optional[ProxyConfig] = None,
        user_agent: Optional[str] = None,
        viewport: Optional[ViewportSize] = None,
        locale: str = "en-US",
        timezone: str = "America/New_York",
        session: Optional[str] = None,
        extra_args: Optional[List[str]] = None,
    ) -> None:
        self._browser_type: BrowserType = browser
        self._headless = headless
        self._stealth = stealth
        self._proxy = proxy
        self._user_agent = user_agent or (random_user_agent() if stealth else None)
        self._viewport = viewport or {"width": 1280, "height": 800}
        self._locale = locale
        self._timezone = timezone
        self._extra_args = extra_args or []
        self._session = Session(session) if session else None

        # Internal Playwright objects (set on __enter__)
        self._playwright: Any = None
        self._browser_obj: Any = None
        self._context: Any = None

    # ------------------------------------------------------------------
    # Context manager
    # ------------------------------------------------------------------

    def __enter__(self) -> "Browser":
        from playwright.sync_api import sync_playwright  # type: ignore[import]

        self._playwright = sync_playwright().start()
        engine = getattr(self._playwright, self._browser_type)

        launch_args: Dict[str, Any] = {
            "headless": self._headless,
            "args": self._extra_args,
        }
        if self._proxy:
            launch_args["proxy"] = self._proxy

        self._browser_obj = engine.launch(**launch_args)

        context_args: Dict[str, Any] = {
            "viewport": self._viewport,
            "locale": self._locale,
            "timezone_id": self._timezone,
        }
        if self._user_agent:
            context_args["user_agent"] = self._user_agent

        self._context = self._browser_obj.new_context(**context_args)

        if self._session and self._session.exists:
            cookies = self._session.load_cookies()
            if cookies:
                self._context.add_cookies(cookies)

        return self

    def __exit__(self, *_: Any) -> None:
        if self._session and self._context:
            self._session.save_cookies(self._context.cookies())
        if self._context:
            self._context.close()
        if self._browser_obj:
            self._browser_obj.close()
        if self._playwright:
            self._playwright.stop()

    # ------------------------------------------------------------------
    # Page management
    # ------------------------------------------------------------------

    def open(
        self,
        url: str,
        *,
        wait_until: str = "load",
        timeout: int = 30_000,
    ) -> Page:
        """Open *url* in a new tab and return a :class:`~browserbase.Page`."""
        if self._context is None:
            raise BrowserNotStartedError(
                "Browser not started. Use it as a context manager: "
                "`with Browser() as browser:`"
            )
        pw_page = self._context.new_page()
        if self._stealth:
            apply_stealth_sync(pw_page)
        page = Page(pw_page)
        page.goto(url, wait_until=wait_until, timeout=timeout)
        return page

    def new_page(self) -> Page:
        """Open a blank new tab and return a :class:`~browserbase.Page`."""
        if self._context is None:
            raise BrowserNotStartedError(
                "Browser not started. Use it as a context manager."
            )
        pw_page = self._context.new_page()
        if self._stealth:
            apply_stealth_sync(pw_page)
        return Page(pw_page)

    def set_cookies(self, cookies: List[Cookie]) -> None:
        """Add cookies to the browser context."""
        if self._context is None:
            raise BrowserNotStartedError("Browser not started.")
        self._context.add_cookies(cookies)

    def get_cookies(self) -> List[Cookie]:
        """Return all cookies in the browser context."""
        if self._context is None:
            raise BrowserNotStartedError("Browser not started.")
        return self._context.cookies()

    def clear_cookies(self) -> None:
        """Clear all cookies from the browser context."""
        if self._context is None:
            raise BrowserNotStartedError("Browser not started.")
        self._context.clear_cookies()

    @property
    def raw(self) -> Any:
        """Access the underlying Playwright browser context directly."""
        return self._context

    def __repr__(self) -> str:
        return (
            f"Browser(engine={self._browser_type!r}, "
            f"headless={self._headless}, stealth={self._stealth})"
        )


# ---------------------------------------------------------------------------
# Async Browser
# ---------------------------------------------------------------------------


class AsyncBrowser:
    """Asynchronous browser controller.

    Mirrors :class:`Browser` but all methods are coroutines and the class is
    an async context manager.

    Example::

        async with AsyncBrowser() as browser:
            page = await browser.open("https://example.com")
            data = await page.extract({"title": "h1"})
    """

    def __init__(
        self,
        browser: BrowserType = "chromium",
        *,
        headless: bool = True,
        stealth: bool = True,
        proxy: Optional[ProxyConfig] = None,
        user_agent: Optional[str] = None,
        viewport: Optional[ViewportSize] = None,
        locale: str = "en-US",
        timezone: str = "America/New_York",
        session: Optional[str] = None,
        extra_args: Optional[List[str]] = None,
    ) -> None:
        self._browser_type = browser
        self._headless = headless
        self._stealth = stealth
        self._proxy = proxy
        self._user_agent = user_agent or (random_user_agent() if stealth else None)
        self._viewport = viewport or {"width": 1280, "height": 800}
        self._locale = locale
        self._timezone = timezone
        self._extra_args = extra_args or []
        self._session = Session(session) if session else None

        self._playwright: Any = None
        self._browser_obj: Any = None
        self._context: Any = None

    async def __aenter__(self) -> "AsyncBrowser":
        from playwright.async_api import async_playwright  # type: ignore[import]

        self._playwright = await async_playwright().start()
        engine = getattr(self._playwright, self._browser_type)

        launch_args: Dict[str, Any] = {
            "headless": self._headless,
            "args": self._extra_args,
        }
        if self._proxy:
            launch_args["proxy"] = self._proxy

        self._browser_obj = await engine.launch(**launch_args)

        context_args: Dict[str, Any] = {
            "viewport": self._viewport,
            "locale": self._locale,
            "timezone_id": self._timezone,
        }
        if self._user_agent:
            context_args["user_agent"] = self._user_agent

        self._context = await self._browser_obj.new_context(**context_args)

        if self._session and self._session.exists:
            cookies = self._session.load_cookies()
            if cookies:
                await self._context.add_cookies(cookies)

        return self

    async def __aexit__(self, *_: Any) -> None:
        if self._session and self._context:
            self._session.save_cookies(await self._context.cookies())
        if self._context:
            await self._context.close()
        if self._browser_obj:
            await self._browser_obj.close()
        if self._playwright:
            await self._playwright.stop()

    async def open(
        self,
        url: str,
        *,
        wait_until: str = "load",
        timeout: int = 30_000,
    ) -> AsyncPage:
        """Open *url* in a new tab and return an :class:`~browserbase.AsyncPage`."""
        if self._context is None:
            raise BrowserNotStartedError(
                "Browser not started. Use it as an async context manager: "
                "`async with AsyncBrowser() as browser:`"
            )
        pw_page = await self._context.new_page()
        if self._stealth:
            await apply_stealth_async(pw_page)
        page = AsyncPage(pw_page)
        await page.goto(url, wait_until=wait_until, timeout=timeout)
        return page

    async def new_page(self) -> AsyncPage:
        """Open a blank new tab and return an :class:`~browserbase.AsyncPage`."""
        if self._context is None:
            raise BrowserNotStartedError("Browser not started.")
        pw_page = await self._context.new_page()
        if self._stealth:
            await apply_stealth_async(pw_page)
        return AsyncPage(pw_page)

    async def set_cookies(self, cookies: List[Cookie]) -> None:
        if self._context is None:
            raise BrowserNotStartedError("Browser not started.")
        await self._context.add_cookies(cookies)

    async def get_cookies(self) -> List[Cookie]:
        if self._context is None:
            raise BrowserNotStartedError("Browser not started.")
        return await self._context.cookies()

    async def clear_cookies(self) -> None:
        if self._context is None:
            raise BrowserNotStartedError("Browser not started.")
        await self._context.clear_cookies()

    @property
    def raw(self) -> Any:
        return self._context

    def __repr__(self) -> str:
        return (
            f"AsyncBrowser(engine={self._browser_type!r}, "
            f"headless={self._headless}, stealth={self._stealth})"
        )
