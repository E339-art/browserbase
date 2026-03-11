"""Custom exceptions for browserbase."""


class BrowserbaseError(Exception):
    """Base exception for all browserbase errors."""


class BrowserNotStartedError(BrowserbaseError):
    """Raised when attempting to use a browser that hasn't been started."""


class PageNotFoundError(BrowserbaseError):
    """Raised when a page or element cannot be found."""


class NavigationError(BrowserbaseError):
    """Raised when navigation to a URL fails."""


class ExtractionError(BrowserbaseError):
    """Raised when data extraction from a page fails."""


class SessionError(BrowserbaseError):
    """Raised when a session operation fails."""


class TimeoutError(BrowserbaseError):  # noqa: A001
    """Raised when a browser operation times out."""
