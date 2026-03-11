"""browserbase — The Python browser automation library that doesn't get in your way.

Key classes
-----------
Browser
    Synchronous browser controller (context manager).
AsyncBrowser
    Asynchronous browser controller (async context manager).
Page
    Synchronous page wrapper with a clean, chainable API.
AsyncPage
    Asynchronous page wrapper.

Session utilities
-----------------
list_sessions
    List all saved sessions.
delete_session
    Delete a saved session.

Quick start
-----------
Synchronous::

    from browserbase import Browser

    with Browser() as browser:
        page = browser.open("https://news.ycombinator.com")
        stories = page.extract({
            "titles": [".titleline > a"],
            "points": [".score"],
        })
        print(stories)

Asynchronous::

    import asyncio
    from browserbase import AsyncBrowser

    async def main():
        async with AsyncBrowser() as browser:
            page = await browser.open("https://news.ycombinator.com")
            stories = await page.extract({
                "titles": [".titleline > a"],
                "points": [".score"],
            })
            print(stories)

    asyncio.run(main())
"""

__version__ = "0.1.0"
__author__ = "E339-art"
__license__ = "MIT"

from .browser import AsyncBrowser, Browser
from .exceptions import (
    BrowserbaseError,
    BrowserNotStartedError,
    ExtractionError,
    NavigationError,
    PageNotFoundError,
    SessionError,
    TimeoutError,
)
from .page import AsyncPage, Page
from .session import Session, delete_session, list_sessions

__all__ = [
    # Core
    "Browser",
    "AsyncBrowser",
    "Page",
    "AsyncPage",
    # Sessions
    "Session",
    "list_sessions",
    "delete_session",
    # Exceptions
    "BrowserbaseError",
    "BrowserNotStartedError",
    "ExtractionError",
    "NavigationError",
    "PageNotFoundError",
    "SessionError",
    "TimeoutError",
]
