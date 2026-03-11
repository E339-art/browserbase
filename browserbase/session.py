"""Session management — persist and restore browser state (cookies, localStorage).

Sessions allow you to save your authenticated browser state so that subsequent
runs can skip the login flow entirely.

Example
-------
    from browserbase import Browser

    with Browser(session="my-session") as browser:
        page = browser.open("https://example.com/login")
        page.fill("#username", "user@example.com")
        page.fill("#password", "s3cr3t")
        page.click("button[type=submit]")
        # Session is saved automatically when the browser closes

    # Next run — already logged in
    with Browser(session="my-session") as browser:
        page = browser.open("https://example.com/dashboard")
        # No login needed!
"""
from __future__ import annotations

import json
import os
import pathlib
from typing import Any, Dict, List, Optional


class Session:
    """Manages persistence of browser state to disk."""

    DEFAULT_DIR = pathlib.Path.home() / ".browserbase" / "sessions"

    def __init__(self, name: str, directory: Optional[pathlib.Path] = None) -> None:
        self.name = name
        self.directory = directory or self.DEFAULT_DIR
        self.directory.mkdir(parents=True, exist_ok=True)
        self._path = self.directory / f"{name}.json"
        self._data: Dict[str, Any] = self._load()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    @property
    def exists(self) -> bool:
        """Return True if this session has saved state."""
        return self._path.exists()

    def clear(self) -> None:
        """Delete all saved state for this session."""
        if self._path.exists():
            self._path.unlink()
        self._data = {}

    def save_cookies(self, cookies: List[Dict[str, Any]]) -> None:
        self._data["cookies"] = cookies
        self._persist()

    def load_cookies(self) -> List[Dict[str, Any]]:
        return self._data.get("cookies", [])

    def save_storage(self, origin: str, storage: Dict[str, Any]) -> None:
        self._data.setdefault("storage", {})[origin] = storage
        self._persist()

    def load_storage(self, origin: str) -> Dict[str, Any]:
        return self._data.get("storage", {}).get(origin, {})

    def set(self, key: str, value: Any) -> None:
        """Store an arbitrary value in the session."""
        self._data[key] = value
        self._persist()

    def get(self, key: str, default: Any = None) -> Any:
        """Retrieve an arbitrary value from the session."""
        return self._data.get(key, default)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _load(self) -> Dict[str, Any]:
        if self._path.exists():
            try:
                return json.loads(self._path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                return {}
        return {}

    def _persist(self) -> None:
        self._path.write_text(
            json.dumps(self._data, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def __repr__(self) -> str:
        return f"Session(name={self.name!r}, path={self._path})"


def list_sessions(directory: Optional[pathlib.Path] = None) -> List[str]:
    """Return the names of all saved sessions."""
    d = directory or Session.DEFAULT_DIR
    if not d.exists():
        return []
    return [p.stem for p in d.glob("*.json")]


def delete_session(name: str, directory: Optional[pathlib.Path] = None) -> bool:
    """Delete a saved session. Returns True if it existed."""
    s = Session(name, directory)
    if s.exists:
        s.clear()
        return True
    return False
