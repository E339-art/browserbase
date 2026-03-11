"""Tests for the stealth module."""
import pytest
from unittest.mock import AsyncMock, MagicMock

from browserbase.stealth import (
    _USER_AGENTS,
    apply_stealth_async,
    apply_stealth_sync,
    random_user_agent,
)


class TestRandomUserAgent:
    def test_returns_string(self):
        ua = random_user_agent()
        assert isinstance(ua, str)
        assert len(ua) > 0

    def test_returns_known_user_agent(self):
        ua = random_user_agent()
        assert ua in _USER_AGENTS

    def test_randomness(self):
        # With enough calls, we should see multiple different user agents
        agents = {random_user_agent() for _ in range(50)}
        assert len(agents) > 1


class TestApplyStealthSync:
    def test_adds_init_script(self):
        page = MagicMock()
        apply_stealth_sync(page)
        page.add_init_script.assert_called_once()

    def test_script_patches_webdriver(self):
        page = MagicMock()
        apply_stealth_sync(page)
        script = page.add_init_script.call_args[0][0]
        assert "webdriver" in script

    def test_script_patches_plugins(self):
        page = MagicMock()
        apply_stealth_sync(page)
        script = page.add_init_script.call_args[0][0]
        assert "plugins" in script


@pytest.mark.asyncio
class TestApplyStealthAsync:
    async def test_adds_init_script(self):
        page = AsyncMock()
        await apply_stealth_async(page)
        page.add_init_script.assert_called_once()

    async def test_script_patches_webdriver(self):
        page = AsyncMock()
        await apply_stealth_async(page)
        script = page.add_init_script.call_args[0][0]
        assert "webdriver" in script
