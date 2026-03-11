"""Tests for the data extraction module."""
import pytest
from unittest.mock import MagicMock, AsyncMock

from browserbase.extract import Extractor, _parse_expression, _apply_transform


class TestParseExpression:
    def test_simple_selector(self):
        selector, attr, transform = _parse_expression("h1")
        assert selector == "h1"
        assert attr is None
        assert transform is None

    def test_selector_with_attribute(self):
        selector, attr, transform = _parse_expression("a@href")
        assert selector == "a"
        assert attr == "href"
        assert transform is None

    def test_selector_with_transform(self):
        selector, attr, transform = _parse_expression(".price | float")
        assert selector == ".price"
        assert attr is None
        assert transform == "float"

    def test_selector_with_attribute_and_transform(self):
        selector, attr, transform = _parse_expression("div@data-count | int")
        assert selector == "div"
        assert attr == "data-count"
        assert transform == "int"

    def test_css_class_selector(self):
        selector, attr, transform = _parse_expression(".hero-image@src")
        assert selector == ".hero-image"
        assert attr == "src"

    def test_complex_css_selector(self):
        selector, attr, transform = _parse_expression(".titleline > a")
        assert selector == ".titleline > a"
        assert attr is None
        assert transform is None


class TestApplyTransform:
    def test_int_transform(self):
        assert _apply_transform("42 points", "int") == 42

    def test_int_transform_negative(self):
        assert _apply_transform("-5", "int") == -5

    def test_float_transform(self):
        assert _apply_transform("$19.99", "float") == 19.99

    def test_strip_transform(self):
        assert _apply_transform("  hello  ", "strip") == "hello"

    def test_lower_transform(self):
        assert _apply_transform("HELLO", "lower") == "hello"

    def test_upper_transform(self):
        assert _apply_transform("hello", "upper") == "HELLO"

    def test_bool_transform_truthy(self):
        assert _apply_transform("yes", "bool") is True

    def test_bool_transform_falsy(self):
        assert _apply_transform("false", "bool") is False
        assert _apply_transform("0", "bool") is False
        assert _apply_transform("", "bool") is False

    def test_no_transform(self):
        assert _apply_transform("hello", None) == "hello"

    def test_unknown_transform_passthrough(self):
        assert _apply_transform("hello", "unknown") == "hello"

    def test_int_empty_string(self):
        assert _apply_transform("no numbers", "int") is None


class TestExtractorSync:
    def _make_page(self, elements: dict):
        """Create a mock sync Playwright page."""
        page = MagicMock()

        def query_selector(selector):
            if selector in elements:
                el = MagicMock()
                value = elements[selector]
                el.inner_text.return_value = value
                el.get_attribute.return_value = value
                return el
            return None

        def query_selector_all(selector):
            if selector in elements:
                value = elements[selector]
                values = value if isinstance(value, list) else [value]
                els = []
                for v in values:
                    el = MagicMock()
                    el.inner_text.return_value = v
                    el.get_attribute.return_value = v
                    els.append(el)
                return els
            return []

        page.query_selector.side_effect = query_selector
        page.query_selector_all.side_effect = query_selector_all
        return page

    def test_simple_text_extraction(self):
        page = self._make_page({"h1": "Hello World"})
        extractor = Extractor()
        result = extractor.extract_sync(page, {"title": "h1"})
        assert result == {"title": "Hello World"}

    def test_missing_element_returns_none(self):
        page = self._make_page({})
        extractor = Extractor()
        result = extractor.extract_sync(page, {"title": "h1"})
        assert result == {"title": None}

    def test_list_extraction(self):
        page = self._make_page({"li": ["item1", "item2", "item3"]})
        extractor = Extractor()
        result = extractor.extract_sync(page, {"items": ["li"]})
        assert result == {"items": ["item1", "item2", "item3"]}

    def test_transform_application(self):
        page = self._make_page({".score": "42 points"})
        extractor = Extractor()
        result = extractor.extract_sync(page, {"score": ".score | int"})
        assert result == {"score": 42}

    def test_multiple_fields(self):
        page = self._make_page({"h1": "Title", "p": "Description"})
        extractor = Extractor()
        result = extractor.extract_sync(page, {"title": "h1", "desc": "p"})
        assert result == {"title": "Title", "desc": "Description"}


@pytest.mark.asyncio
class TestExtractorAsync:
    def _make_async_page(self, elements: dict):
        """Create a mock async Playwright page."""
        page = AsyncMock()

        async def query_selector(selector):
            if selector in elements:
                el = AsyncMock()
                value = elements[selector]
                el.inner_text.return_value = value
                el.get_attribute.return_value = value
                return el
            return None

        async def query_selector_all(selector):
            if selector in elements:
                value = elements[selector]
                values = value if isinstance(value, list) else [value]
                els = []
                for v in values:
                    el = AsyncMock()
                    el.inner_text.return_value = v
                    el.get_attribute.return_value = v
                    els.append(el)
                return els
            return []

        page.query_selector.side_effect = query_selector
        page.query_selector_all.side_effect = query_selector_all
        return page

    async def test_simple_text_extraction(self):
        page = self._make_async_page({"h1": "Hello Async"})
        extractor = Extractor()
        result = await extractor.extract_async(page, {"title": "h1"})
        assert result == {"title": "Hello Async"}

    async def test_list_extraction(self):
        page = self._make_async_page({"li": ["a", "b", "c"]})
        extractor = Extractor()
        result = await extractor.extract_async(page, {"items": ["li"]})
        assert result == {"items": ["a", "b", "c"]}
