# Changelog

All notable changes to browserbase will be documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-03-11

### Added
- `Browser` and `AsyncBrowser` context managers wrapping Playwright
- `Page` and `AsyncPage` wrappers with a clean, chainable API
- Schema-based data extraction via `page.extract(schema)`
  - CSS selector support
  - Attribute extraction (`selector@attr`)
  - Transform pipeline (`selector | int/float/strip/lower/upper/bool`)
  - List extraction (`["selector"]`)
- Built-in anti-detection (`stealth=True` by default)
  - Randomized user-agent rotation
  - `navigator.webdriver` patch
  - Plugin spoofing, language overrides, WebGL masking
- Persistent session management (cookies saved to `~/.browserbase/sessions/`)
- Support for `chromium`, `firefox`, and `webkit` engines
- Full async support with `AsyncBrowser` / `AsyncPage`
- Proxy configuration support
- Custom viewport, locale, and timezone settings
- `page.screenshot()` and `page.pdf()` helpers
- 6 ready-to-run examples in `examples/`
- Comprehensive test suite with >90% coverage
- GitHub Actions CI for Python 3.9–3.12
