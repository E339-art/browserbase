"""Data extraction utilities for browserbase.

Provides a schema-driven approach to extracting structured data from pages.

Schema syntax
-------------
A schema is a dict mapping output keys to selector expressions.

Selector expression syntax:
  "css-selector"              → extract text of the first matching element
  ["css-selector"]            → extract text of ALL matching elements (returns list)
  "css-selector@attr"         → extract the value of `attr` attribute
  "css-selector | transform"  → apply a transform: int, float, strip, lower, upper

Examples
--------
schema = {
    "title": "h1",
    "price": ".price | float",
    "links": ["a@href"],
    "image": "img.hero@src",
}
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Union

from .exceptions import ExtractionError
from .types import ExtractSchema


def _parse_expression(expr: str) -> tuple[str, Optional[str], Optional[str]]:
    """Parse a selector expression into (selector, attribute, transform)."""
    transform: Optional[str] = None
    attribute: Optional[str] = None

    # Split on pipe for transform
    if "|" in expr:
        parts = expr.split("|", 1)
        expr = parts[0].strip()
        transform = parts[1].strip()

    # Split on @ for attribute
    if "@" in expr:
        parts = expr.rsplit("@", 1)
        expr = parts[0].strip()
        attribute = parts[1].strip()

    return expr, attribute, transform


def _apply_transform(value: str, transform: Optional[str]) -> Any:
    """Apply a named transform to an extracted string value."""
    if transform is None:
        return value
    t = transform.lower()
    if t == "int":
        cleaned = re.sub(r"[^\d-]", "", value)
        return int(cleaned) if cleaned else None
    if t == "float":
        cleaned = re.sub(r"[^\d.\-]", "", value)
        return float(cleaned) if cleaned else None
    if t == "strip":
        return value.strip()
    if t == "lower":
        return value.lower()
    if t == "upper":
        return value.upper()
    if t == "bool":
        return value.strip().lower() not in ("", "false", "0", "no", "none")
    return value


class Extractor:
    """Extracts structured data from Playwright pages using a schema dict."""

    def extract_sync(
        self,
        page: Any,  # playwright.sync_api.Page
        schema: ExtractSchema,
    ) -> Dict[str, Any]:
        """Extract data from a sync Playwright page using *schema*."""
        result: Dict[str, Any] = {}
        for key, expression in schema.items():
            try:
                result[key] = self._extract_one_sync(page, expression)
            except Exception as exc:
                raise ExtractionError(
                    f"Failed to extract '{key}' with expression {expression!r}: {exc}"
                ) from exc
        return result

    async def extract_async(
        self,
        page: Any,  # playwright.async_api.Page
        schema: ExtractSchema,
    ) -> Dict[str, Any]:
        """Extract data from an async Playwright page using *schema*."""
        result: Dict[str, Any] = {}
        for key, expression in schema.items():
            try:
                result[key] = await self._extract_one_async(page, expression)
            except Exception as exc:
                raise ExtractionError(
                    f"Failed to extract '{key}' with expression {expression!r}: {exc}"
                ) from exc
        return result

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _extract_one_sync(self, page: Any, expression: Union[str, List[str]]) -> Any:
        if isinstance(expression, list):
            # List expression → collect all matches
            inner = expression[0]
            selector, attribute, transform = _parse_expression(inner)
            elements = page.query_selector_all(selector)
            values = []
            for el in elements:
                raw = el.get_attribute(attribute) if attribute else el.inner_text()
                values.append(_apply_transform(raw or "", transform))
            return values
        selector, attribute, transform = _parse_expression(expression)
        el = page.query_selector(selector)
        if el is None:
            return None
        raw = el.get_attribute(attribute) if attribute else el.inner_text()
        return _apply_transform(raw or "", transform)

    async def _extract_one_async(
        self, page: Any, expression: Union[str, List[str]]
    ) -> Any:
        if isinstance(expression, list):
            inner = expression[0]
            selector, attribute, transform = _parse_expression(inner)
            elements = await page.query_selector_all(selector)
            values = []
            for el in elements:
                raw = (
                    await el.get_attribute(attribute)
                    if attribute
                    else await el.inner_text()
                )
                values.append(_apply_transform(raw or "", transform))
            return values
        selector, attribute, transform = _parse_expression(expression)
        el = await page.query_selector(selector)
        if el is None:
            return None
        raw = (
            await el.get_attribute(attribute) if attribute else await el.inner_text()
        )
        return _apply_transform(raw or "", transform)


# Module-level singleton
_extractor = Extractor()
