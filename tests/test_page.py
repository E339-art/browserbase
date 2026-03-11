"""Tests for the Page wrapper classes."""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from browserbase.exceptions import NavigationError
from browserbase.page import AsyncPage, Page


def make_sync_pw_page(url: str = "https://example.com") -> MagicMock:
    page = MagicMock()
    page.url = url
    page.title.return_value = "Example"
    page.content.return_value = "<html></html>"
    return page


def make_async_pw_page(url: str = "https://example.com") -> AsyncMock:
    page = AsyncMock()
    page.url = url
    page.title.return_value = "Example"
    page.content.return_value = "<html></html>"
    return page


class TestPage:
    def test_url_property(self):
        pw = make_sync_pw_page("https://test.com")
        page = Page(pw)
        assert page.url == "https://test.com"

    def test_title_property(self):
        pw = make_sync_pw_page()
        page = Page(pw)
        assert page.title == "Example"

    def test_html_property(self):
        pw = make_sync_pw_page()
        page = Page(pw)
        assert page.html == "<html></html>"

    def test_goto_calls_playwright(self):
        pw = make_sync_pw_page()
        page = Page(pw)
        result = page.goto("https://example.com")
        pw.goto.assert_called_once_with(
            "https://example.com", wait_until="load", timeout=30_000
        )
        assert result is page  # chainable

    def test_goto_raises_navigation_error_on_failure(self):
        pw = make_sync_pw_page()
        pw.goto.side_effect = Exception("network error")
        page = Page(pw)
        with pytest.raises(NavigationError):
            page.goto("https://example.com")

    def test_click_is_chainable(self):
        pw = make_sync_pw_page()
        page = Page(pw)
        result = page.click("button")
        pw.click.assert_called_once_with("button", timeout=10_000)
        assert result is page

    def test_fill_is_chainable(self):
        pw = make_sync_pw_page()
        page = Page(pw)
        result = page.fill("#input", "hello")
        pw.fill.assert_called_once_with("#input", "hello", timeout=10_000)
        assert result is page

    def test_scroll_executes_js(self):
        pw = make_sync_pw_page()
        page = Page(pw)
        page.scroll(0, 300)
        pw.evaluate.assert_called_once_with("window.scrollBy(0, 300)")

    def test_scroll_to_bottom_executes_js(self):
        pw = make_sync_pw_page()
        page = Page(pw)
        page.scroll_to_bottom()
        pw.evaluate.assert_called()

    def test_text_returns_inner_text(self):
        pw = make_sync_pw_page()
        el = MagicMock()
        el.inner_text.return_value = "Hello"
        pw.query_selector.return_value = el
        page = Page(pw)
        assert page.text("h1") == "Hello"

    def test_text_returns_none_when_missing(self):
        pw = make_sync_pw_page()
        pw.query_selector.return_value = None
        page = Page(pw)
        assert page.text("h1") is None

    def test_texts_returns_all(self):
        pw = make_sync_pw_page()
        els = [MagicMock(), MagicMock()]
        els[0].inner_text.return_value = "a"
        els[1].inner_text.return_value = "b"
        pw.query_selector_all.return_value = els
        page = Page(pw)
        assert page.texts("li") == ["a", "b"]

    def test_attr_returns_attribute(self):
        pw = make_sync_pw_page()
        el = MagicMock()
        el.get_attribute.return_value = "https://example.com"
        pw.query_selector.return_value = el
        page = Page(pw)
        assert page.attr("a", "href") == "https://example.com"

    def test_raw_returns_playwright_page(self):
        pw = make_sync_pw_page()
        page = Page(pw)
        assert page.raw is pw

    def test_repr(self):
        pw = make_sync_pw_page("https://example.com")
        page = Page(pw)
        assert "example.com" in repr(page)

    def test_chaining(self):
        pw = make_sync_pw_page()
        page = Page(pw)
        # Should not raise; all chainable methods return self
        result = page.click("a").fill("#x", "y").scroll(0, 100)
        assert result is page


@pytest.mark.asyncio
class TestAsyncPage:
    async def test_url_property(self):
        pw = make_async_pw_page("https://async.test")
        page = AsyncPage(pw)
        assert page.url == "https://async.test"

    async def test_goto_is_awaitable_and_chainable(self):
        pw = make_async_pw_page()
        page = AsyncPage(pw)
        result = await page.goto("https://example.com")
        pw.goto.assert_called_once()
        assert result is page

    async def test_goto_raises_navigation_error(self):
        pw = make_async_pw_page()
        pw.goto.side_effect = Exception("timeout")
        page = AsyncPage(pw)
        with pytest.raises(NavigationError):
            await page.goto("https://example.com")

    async def test_click_is_chainable(self):
        pw = make_async_pw_page()
        page = AsyncPage(pw)
        result = await page.click("button")
        assert result is page

    async def test_fill_is_chainable(self):
        pw = make_async_pw_page()
        page = AsyncPage(pw)
        result = await page.fill("#input", "value")
        assert result is page

    async def test_text_returns_inner_text(self):
        pw = make_async_pw_page()
        el = AsyncMock()
        el.inner_text.return_value = "Async Hello"
        pw.query_selector.return_value = el
        page = AsyncPage(pw)
        assert await page.text("h1") == "Async Hello"

    async def test_text_returns_none_when_missing(self):
        pw = make_async_pw_page()
        pw.query_selector.return_value = None
        page = AsyncPage(pw)
        assert await page.text("h1") is None
