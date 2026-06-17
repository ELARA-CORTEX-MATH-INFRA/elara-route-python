"""
ORGANISATION: ELARA·CORTEX
             Mathematical infrastructure for complex systems
             Institute for Decision Systems & Number Theory
AUTHOR:      .LEKOLA · CODE ATELIER
GITHUB_ORG:  ELARA-CORTEX-MATH-INFRA

NODE_ID:     SDK-PY-ROUTE-EXCEPTIONS
PROJECT_ID:  elara-route-python
PARENT_NODE: sdk/python/elara_route
PURPOSE:     Typed exceptions mapping Elara Route API HTTP error codes.

CHANGE_ID:   CHG-20260617-SDK-FULL
CHANGE_NOTE: Full SDK build — removed STUDIO from header.
"""


class ElaraError(Exception):
    """Base exception for all Elara SDK errors."""

    def __init__(self, message: str, status_code: int = None, detail: str = None):
        super().__init__(message)
        self.status_code = status_code
        self.detail = detail


class ElaraAuthError(ElaraError):
    """Raised when the API key is missing or invalid (HTTP 401/403)."""


class ElaraRateLimitError(ElaraError):
    """Raised when the rate limit is exceeded (HTTP 429)."""

    def __init__(self, message: str, retry_after: int = None):
        super().__init__(message, status_code=429)
        self.retry_after = retry_after


class ElaraValidationError(ElaraError):
    """Raised when the request parameters are invalid (HTTP 422)."""
