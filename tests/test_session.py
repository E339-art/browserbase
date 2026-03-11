"""Tests for the session management module."""
import json
import pathlib
import tempfile

import pytest

from browserbase.session import Session, delete_session, list_sessions


@pytest.fixture
def tmp_session_dir(tmp_path: pathlib.Path) -> pathlib.Path:
    return tmp_path / "sessions"


class TestSession:
    def test_new_session_does_not_exist(self, tmp_session_dir):
        s = Session("test", tmp_session_dir)
        assert not s.exists

    def test_save_and_load_cookies(self, tmp_session_dir):
        cookies = [{"name": "session_id", "value": "abc123", "domain": "example.com"}]
        s = Session("test", tmp_session_dir)
        s.save_cookies(cookies)
        assert s.exists
        loaded = s.load_cookies()
        assert loaded == cookies

    def test_load_cookies_empty_when_no_session(self, tmp_session_dir):
        s = Session("empty", tmp_session_dir)
        assert s.load_cookies() == []

    def test_set_and_get_arbitrary_values(self, tmp_session_dir):
        s = Session("test", tmp_session_dir)
        s.set("user_id", 42)
        s.set("username", "alice")
        assert s.get("user_id") == 42
        assert s.get("username") == "alice"

    def test_get_default_value(self, tmp_session_dir):
        s = Session("test", tmp_session_dir)
        assert s.get("nonexistent", "default") == "default"
        assert s.get("nonexistent") is None

    def test_clear_deletes_session_file(self, tmp_session_dir):
        s = Session("test", tmp_session_dir)
        s.set("key", "value")
        assert s.exists
        s.clear()
        assert not s.exists

    def test_persistence_across_instances(self, tmp_session_dir):
        s1 = Session("test", tmp_session_dir)
        s1.set("token", "secret")

        s2 = Session("test", tmp_session_dir)
        assert s2.get("token") == "secret"

    def test_session_file_is_valid_json(self, tmp_session_dir):
        s = Session("test", tmp_session_dir)
        s.set("foo", "bar")
        path = tmp_session_dir / "test.json"
        data = json.loads(path.read_text())
        assert data["foo"] == "bar"

    def test_save_and_load_storage(self, tmp_session_dir):
        s = Session("test", tmp_session_dir)
        storage = {"key1": "val1", "key2": "val2"}
        s.save_storage("https://example.com", storage)
        loaded = s.load_storage("https://example.com")
        assert loaded == storage

    def test_load_storage_empty_for_unknown_origin(self, tmp_session_dir):
        s = Session("test", tmp_session_dir)
        assert s.load_storage("https://unknown.com") == {}

    def test_repr(self, tmp_session_dir):
        s = Session("my-session", tmp_session_dir)
        assert "my-session" in repr(s)


class TestListSessions:
    def test_empty_directory_returns_empty_list(self, tmp_session_dir):
        assert list_sessions(tmp_session_dir) == []

    def test_lists_saved_sessions(self, tmp_session_dir):
        Session("alpha", tmp_session_dir).set("x", 1)
        Session("beta", tmp_session_dir).set("x", 2)
        sessions = list_sessions(tmp_session_dir)
        assert sorted(sessions) == ["alpha", "beta"]

    def test_nonexistent_directory_returns_empty_list(self, tmp_path):
        assert list_sessions(tmp_path / "nonexistent") == []


class TestDeleteSession:
    def test_delete_existing_session(self, tmp_session_dir):
        Session("to-delete", tmp_session_dir).set("x", 1)
        result = delete_session("to-delete", tmp_session_dir)
        assert result is True
        assert "to-delete" not in list_sessions(tmp_session_dir)

    def test_delete_nonexistent_session(self, tmp_session_dir):
        result = delete_session("ghost", tmp_session_dir)
        assert result is False
