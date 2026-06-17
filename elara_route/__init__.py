"""
ORGANISATION: ELARA·CORTEX
             Mathematical infrastructure for complex systems
             Institute for Decision Systems & Number Theory
AUTHOR:      .LEKOLA · CODE ATELIER
GITHUB_ORG:  ELARA-CORTEX-MATH-INFRA

NODE_ID:     SDK-PY-ROUTE-INIT
PROJECT_ID:  elara-route-python
PARENT_NODE: sdk/python/elara_route
PURPOSE:     Package entrypoint — exports ElaraClient, constants, and exceptions.

CHANGE_ID:   CHG-20260617-SDK-FULL
CHANGE_NOTE: Full SDK build — export constants and version from single module.

elara-route — Python SDK for the Elara Route API
https://route.elara-cortex.com/developers

Install:
    pip install elara-route

Quick start:
    from elara_route import ElaraClient
    client = ElaraClient(api_key="elara_xxx")
    route = client.route(from_=[-26.1076, 28.0567], to=[-26.2041, 28.0473])
    print(route["distance_km"], "km —", route["eta_min"], "min")
"""

from .client import ElaraClient
from .constants import ASSET_TYPES, DEFAULT_BASE_URL, NEARBY_CATEGORIES, __version__
from .exceptions import ElaraAuthError, ElaraError, ElaraRateLimitError, ElaraValidationError

__all__ = [
    "ElaraClient",
    "ElaraError",
    "ElaraAuthError",
    "ElaraRateLimitError",
    "ElaraValidationError",
    "ASSET_TYPES",
    "NEARBY_CATEGORIES",
    "DEFAULT_BASE_URL",
    "__version__",
]
