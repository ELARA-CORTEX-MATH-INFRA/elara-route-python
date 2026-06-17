"""
ORGANISATION: ELARA·CORTEX
             Mathematical infrastructure for complex systems
             Institute for Decision Systems & Number Theory
AUTHOR:      .LEKOLA · CODE ATELIER
GITHUB_ORG:  ELARA-CORTEX-MATH-INFRA

NODE_ID:     SDK-PY-ROUTE-TEST-CLIENT
PROJECT_ID:  elara-route-python
PARENT_NODE: sdk/python/tests
PURPOSE:     Unit tests for ElaraClient HTTP wrapper (mocked, no live API key).

CHANGE_ID:   CHG-20260617-SDK-FULL
CHANGE_NOTE: Full SDK test suite.
"""

from __future__ import annotations

import io
import json
import sys
from pathlib import Path
from unittest import mock

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from elara_route import ElaraAuthError, ElaraClient, ElaraRateLimitError, ElaraValidationError
from elara_route.constants import NEARBY_CATEGORIES


def _mock_response(payload: dict, status: int = 200):
    body = json.dumps(payload).encode()
    resp = mock.Mock()
    resp.read.return_value = body
    resp.__enter__ = mock.Mock(return_value=resp)
    resp.__exit__ = mock.Mock(return_value=False)
    return resp


@mock.patch("urllib.request.urlopen")
def test_route_success(mock_urlopen):
    mock_urlopen.return_value = _mock_response(
        {"distance_km": 13.28, "eta_min": 18.4, "engine": ".LEKOLA CORTEX"}
    )
    client = ElaraClient(api_key="elara_test")
    result = client.route(from_=[-26.1, 28.0], to=[-26.2, 28.04])
    assert result["distance_km"] == 13.28
    req = mock_urlopen.call_args[0][0]
    assert req.get_header("X-api-key") == "elara_test"
    assert req.full_url.endswith("/v1/route")


def test_missing_api_key_raises():
    with pytest.raises(ElaraAuthError):
        ElaraClient(api_key="")


@mock.patch("urllib.request.urlopen")
def test_rate_limit(mock_urlopen):
    import urllib.error

    err = urllib.error.HTTPError(
        url="https://route.elara-cortex.com/v1/route",
        code=429,
        msg="Too Many Requests",
        hdrs={"Retry-After": "30"},
        fp=io.BytesIO(b'{"detail":"slow down"}'),
    )
    mock_urlopen.side_effect = err
    client = ElaraClient(api_key="elara_test")
    with pytest.raises(ElaraRateLimitError) as exc:
        client.route(from_=[-26.1, 28.0], to=[-26.2, 28.04])
    assert exc.value.retry_after == 30


def test_nearby_invalid_category():
    client = ElaraClient(api_key="elara_test")
    with pytest.raises(ElaraValidationError):
        client.nearby(lat=-26.1, lon=28.0, category="invalid")


def test_nearby_categories_match_openapi():
    assert "speed_camera" in NEARBY_CATEGORIES
    assert "checkpoint" in NEARBY_CATEGORIES
    assert "all" not in NEARBY_CATEGORIES


@mock.patch("urllib.request.urlopen")
def test_signup_returns_client(mock_urlopen):
    mock_urlopen.return_value = _mock_response({"api_key": "elara_new_key"})
    client = ElaraClient.signup("dev@example.com", "secure-pass-123")
    assert isinstance(client, ElaraClient)
    assert client._key == "elara_new_key"


@mock.patch("urllib.request.urlopen")
def test_av_route(mock_urlopen):
    mock_urlopen.return_value = _mock_response({"distance_km": 5.0, "eta_min": 8.0})
    client = ElaraClient(api_key="elara_test")
    result = client.av_route(from_=[-26.1, 28.0], to=[-26.15, 28.05])
    assert result["distance_km"] == 5.0
    req = mock_urlopen.call_args[0][0]
    assert "/v1/av/route" in req.full_url
