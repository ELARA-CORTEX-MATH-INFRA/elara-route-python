"""
ORGANISATION: ELARA·CORTEX
             Mathematical infrastructure for complex systems
             Institute for Decision Systems & Number Theory
AUTHOR:      .LEKOLA · CODE ATELIER
GITHUB_ORG:  ELARA-CORTEX-MATH-INFRA

NODE_ID:     SDK-PY-ROUTE-EXAMPLE-QUICKSTART
PROJECT_ID:  elara-route-python
PARENT_NODE: sdk/python/examples
PURPOSE:     Runnable quick-start example for Elara Route SDK.

CHANGE_ID:   CHG-20260617-SDK-FULL
CHANGE_NOTE: Full SDK example script.

Usage:
    set ELARA_API_KEY=elara_your_key
    python examples/quickstart.py
"""

from __future__ import annotations

import os
import sys

from elara_route import ElaraClient, ElaraAuthError, ElaraRateLimitError


def main() -> int:
    api_key = os.environ.get("ELARA_API_KEY", "").strip()
    if not api_key:
        print("Set ELARA_API_KEY to your key from https://route.elara-cortex.com/developers")
        return 1

    client = ElaraClient(api_key=api_key)
    try:
        route = client.route(
            from_=[-26.1076, 28.0567],
            to=[-26.2041, 28.0473],
        )
        print(f"Route: {route.get('distance_km', '?')} km — {route.get('eta_min', '?')} min")
        print(f"Engine: {route.get('engine', 'unknown')}")

        usage = client.usage()
        print(f"Quota: {usage}")
        return 0
    except ElaraAuthError:
        print("Invalid API key — check https://route.elara-cortex.com/account")
        return 2
    except ElaraRateLimitError as e:
        print(f"Rate limited — retry after {e.retry_after}s")
        return 3


if __name__ == "__main__":
    sys.exit(main())
