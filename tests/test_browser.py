"""Tests for the Browser and AsyncBrowser classes (unit tests, no real browser)."""
import pytest
from unittest.mock import MagicMock, patch

from browserbase.exceptions import BrowserNotStartedError
from browserbase.browser import Browser, AsyncBrowser


class TestBrowserInit:
    def test_default_params(self):
        b = Browser()
        assert b._browser_type == "chromium"
        assert b._headless is True
        assert b._stealth is True
        assert b._proxy is None
        assert b._session is None

    def test_custom_params(self):
        b = Browser(
            browser="firefox",
            headless=False,
            stealth=False,
            locale="fr-FR",
            timezone="Europe/Paris",
        )
        assert b._browser_type == "firefox"
        assert b._headless is False
        assert b._stealth is False
        assert b._locale == "fr-FR"
        assert b._timezone == "Europe/Paris"

    def test_session_created_when_name_provided(self, tmp_path):
        b = Browser(session="test-session")
        assert b._session is not None
        assert b._session.name == "test-session"

    def test_no_session_by_default(self):
        b = Browser()
        assert b._session is None

    def test_repr(self):
        b = Browser()
        r = repr(b)
        assert "chromium" in r
        assert "headless=True" in r

    def test_stealth_sets_random_user_agent(self):
        b = Browser(stealth=True)
        assert b._user_agent is not None
        assert len(b._user_agent) > 0

    def test_no_stealth_no_default_user_agent(self):
        b = Browser(stealth=False, user_agent=None)
        assert b._user_agent is None

    def test_custom_user_agent_overrides_stealth_default(self):
        b = Browser(stealth=True, user_agent="MyBot/1.0")
        assert b._user_agent == "MyBot/1.0"


class TestBrowserNotStarted:
    def test_open_raises_when_not_started(self):
        b = Browser()
        with pytest.raises(BrowserNotStartedError):
            b.open("https://example.com")

    def test_new_page_raises_when_not_started(self):
        b = Browser()
        with pytest.raises(BrowserNotStartedError):
            b.new_page()

    def test_get_cookies_raises_when_not_started(self):
        b = Browser()
        with pytest.raises(BrowserNotStartedError):
            b.get_cookies()

    def test_set_cookies_raises_when_not_started(self):
        b = Browser()
        with pytest.raises(BrowserNotStartedError):
            b.set_cookies([])

    def test_clear_cookies_raises_when_not_started(self):
        b = Browser()
        with pytest.raises(BrowserNotStartedError):
            b.clear_cookies()


class TestAsyncBrowserInit:
    def test_default_params(self):
        b = AsyncBrowser()
        assert b._browser_type == "chromium"
        assert b._headless is True
        assert b._stealth is True

    def test_repr(self):
        b = AsyncBrowser()
        r = repr(b)
        assert "chromium" in r


@pytest.mark.asyncio
class TestAsyncBrowserNotStarted:
    async def test_open_raises_when_not_started(self):
        b = AsyncBrowser()
        with pytest.raises(BrowserNotStartedError):
            await b.open("https://example.com")

    async def test_new_page_raises_when_not_started(self):
        b = AsyncBrowser()
        with pytest.raises(BrowserNotStartedError):
            await b.new_page()
