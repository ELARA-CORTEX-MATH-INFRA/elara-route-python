"""
ORGANISATION: ELARA·CORTEX
             Mathematical infrastructure for complex systems
             Institute for Decision Systems & Number Theory
AUTHOR:      .LEKOLA · CODE ATELIER
GITHUB_ORG:  ELARA-CORTEX-MATH-INFRA

NODE_ID:     SDK-PY-ROUTE-CONSTANTS
PROJECT_ID:  elara-route-python
PARENT_NODE: sdk/python/elara_route
PURPOSE:     Shared API constants — base URL, categories, version string.

CHANGE_ID:   CHG-20260617-SDK-FULL
CHANGE_NOTE: Full SDK build — public contract constants from OpenAPI 2026-06-16.
"""

from __future__ import annotations

__version__ = "0.1.0"

DEFAULT_BASE_URL = "https://route.elara-cortex.com"
DEFAULT_TIMEOUT = 30

NEARBY_CATEGORIES = frozenset(
    {
        "atm",
        "cafe",
        "charging",
        "checkpoint",
        "food",
        "fuel",
        "hospital",
        "hotel",
        "parking",
        "police",
        "speed_camera",
    }
)

ASSET_TYPES = frozenset({"vehicle", "drone", "robot", "vessel", "person"})
