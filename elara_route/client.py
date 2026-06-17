"""
ORGANISATION: ELARA·CORTEX
             Mathematical infrastructure for complex systems
             Institute for Decision Systems & Number Theory
AUTHOR:      .LEKOLA · CODE ATELIER
GITHUB_ORG:  ELARA-CORTEX-MATH-INFRA

NODE_ID:     SDK-PY-ROUTE-CLIENT
PROJECT_ID:  elara-route-python
PARENT_NODE: sdk/python/elara_route
PURPOSE:     Authenticated HTTP client for Elara Route API endpoints.

CHANGE_ID:   CHG-20260617-SDK-FULL
CHANGE_NOTE: Full SDK — av_route, signup, OpenAPI category enum, constants module.

ElaraClient — the main entry point for the Elara Route SDK.

All algorithm execution happens server-side at route.elara-cortex.com.
This SDK is a thin, authenticated HTTP wrapper — no routing logic ships in this package.
Your IP is 100% protected.
"""
from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional

from .constants import ASSET_TYPES, DEFAULT_BASE_URL, DEFAULT_TIMEOUT, NEARBY_CATEGORIES, __version__
from .exceptions import ElaraAuthError, ElaraError, ElaraRateLimitError, ElaraValidationError


class ElaraClient:
    """
    Elara Route API client.

    Parameters
    ----------
    api_key : str
        Your Elara API key (get one free at https://route.elara-cortex.com/developers).
    timeout : int
        Request timeout in seconds. Default: 30.
    base_url : str
        Override the API base URL (useful for testing).
    """

    def __init__(
        self,
        api_key: str,
        timeout: int = DEFAULT_TIMEOUT,
        base_url: str = DEFAULT_BASE_URL,
    ):
        if not api_key:
            raise ElaraAuthError("api_key is required. Get yours free at https://route.elara-cortex.com/developers")
        self._key = api_key
        self._timeout = timeout
        self._base = base_url.rstrip("/")

    # ── internal HTTP helpers ────────────────────────────────────────────────

    def _request(self, method: str, path: str, body: Optional[dict] = None) -> dict:
        url = self._base + path
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header("Content-Type", "application/json")
        req.add_header("X-API-Key", self._key)
        req.add_header("User-Agent", f"elara-route-python/{__version__}")

        try:
            with urllib.request.urlopen(req, timeout=self._timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body_str = e.read().decode("utf-8", "replace")
            try:
                detail = json.loads(body_str).get("detail", body_str)
            except Exception:
                detail = body_str[:200]

            if e.code in (401, 403):
                raise ElaraAuthError(f"Authentication failed: {detail}", status_code=e.code, detail=detail)
            if e.code == 422:
                raise ElaraValidationError(f"Invalid request: {detail}", status_code=422, detail=detail)
            if e.code == 429:
                retry_after = int(e.headers.get("Retry-After", 60))
                raise ElaraRateLimitError(f"Rate limit exceeded. Retry after {retry_after}s.", retry_after=retry_after)
            raise ElaraError(f"API error {e.code}: {detail}", status_code=e.code, detail=detail)
        except Exception as e:
            raise ElaraError(f"Network error: {e}")

    def _get(self, path: str) -> dict:
        return self._request("GET", path)

    def _post(self, path: str, body: dict) -> dict:
        return self._request("POST", path, body)

    # ── Routing ──────────────────────────────────────────────────────────────

    def route(
        self,
        from_: List[float],
        to: List[float],
        alternatives: bool = False,
    ) -> dict:
        """
        Plan an A→B road route.

        Parameters
        ----------
        from_ : [lat, lon]
            Origin coordinates.
        to : [lat, lon]
            Destination coordinates.
        alternatives : bool
            Request alternative routes (default: False).

        Returns
        -------
        dict with keys: distance_km, eta_min, geometry_latlng, steps, engine, ...

        Example
        -------
        >>> client.route(from_=[-26.1076, 28.0567], to=[-26.2041, 28.0473])
        {'distance_km': 13.28, 'eta_min': 18.4, ...}
        """
        body: Dict[str, Any] = {"from": from_, "to": to}
        if alternatives:
            body["alternatives"] = True
        return self._post("/v1/route", body)

    def reroute(
        self,
        from_: List[float],
        to: List[float],
        progress: float = 0.0,
    ) -> dict:
        """
        Request a compact reroute delta (typically ~80% smaller than a full route).

        Parameters
        ----------
        from_ : [lat, lon]  Current vehicle position.
        to    : [lat, lon]  Destination.
        progress : float    Fraction of original route already completed (0–1).

        Returns
        -------
        dict with reroute delta + full route fields.
        """
        return self._post("/v1/reroute", {"from": from_, "to": to, "progress": progress})

    def matrix(
        self,
        depot: List[float],
        stops: List[List[float]],
    ) -> dict:
        """
        Compute a distance/time matrix between a depot and multiple stops.

        Returns
        -------
        dict with 'distances' key containing an N×N matrix (km).
        """
        return self._post("/v1/matrix", {"depot": depot, "stops": stops})

    def optimize(
        self,
        depot: List[float],
        stops: List[List[float]],
        vehicles: int = 1,
    ) -> dict:
        """
        Find the optimal multi-stop order (VRP solver).

        Returns
        -------
        dict with 'order', 'distance_km', 'improvement_pct', 'guaranteed_never_worse'.
        """
        body: Dict[str, Any] = {"depot": depot, "stops": stops}
        if vehicles > 1:
            body["vehicles"] = vehicles
        return self._post("/v1/optimize", body)

    def drone_route(self, from_: List[float], to: List[float]) -> dict:
        """Air routing along drone corridors where they exist, else direct flight."""
        return self._post("/v1/drone/route", {"from": from_, "to": to})

    def maritime_route(self, from_: List[float], to: List[float]) -> dict:
        """Sea routing between coastal/offshore points."""
        return self._post("/v1/maritime/route", {"from": from_, "to": to})

    def av_route(self, from_: List[float], to: List[float]) -> dict:
        """Autonomous-vehicle routing with corridor-aware geometry where available."""
        return self._post("/v1/av/route", {"from": from_, "to": to})

    # ── Geocoding ────────────────────────────────────────────────────────────

    def geocode(self, query: str) -> dict:
        """
        Convert an address or place name to coordinates.

        Returns
        -------
        dict with 'results' list, each containing lat, lon, name.
        """
        return self._get("/v1/geocode?q=" + urllib.parse.quote(query))

    def reverse(self, lat: float, lon: float) -> dict:
        """Convert coordinates to a human-readable address."""
        return self._get(f"/v1/reverse?lat={lat}&lon={lon}")

    def nearby(self, lat: float, lon: float, category: str = "fuel") -> dict:
        """
        Find nearby places by category.

        Categories (OpenAPI enum): atm, cafe, charging, checkpoint, food, fuel,
        hospital, hotel, parking, police, speed_camera
        """
        if category not in NEARBY_CATEGORIES:
            raise ElaraValidationError(
                f"Invalid category '{category}'. Allowed: {', '.join(sorted(NEARBY_CATEGORIES))}"
            )
        return self._get(f"/v1/nearby?lat={lat}&lon={lon}&category={urllib.parse.quote(category)}")

    # ── Account ──────────────────────────────────────────────────────────────

    @classmethod
    def signup(cls, email: str, password: str, timeout: int = DEFAULT_TIMEOUT) -> "ElaraClient":
        """
        Create a new account and return a client pre-loaded with the issued API key.

        Parameters
        ----------
        email, password : str
            Account credentials (public beta signup at route.elara-cortex.com).

        Returns
        -------
        ElaraClient
            Client authenticated with the new API key from the signup response.
        """
        url = DEFAULT_BASE_URL + "/v1/account/signup"
        body = json.dumps({"email": email, "password": password}).encode()
        req = urllib.request.Request(url, data=body, method="POST")
        req.add_header("Content-Type", "application/json")
        req.add_header("User-Agent", f"elara-route-python/{__version__}")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                payload = json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")
            if e.code == 422:
                raise ElaraValidationError(f"Invalid signup: {detail}", status_code=422, detail=detail)
            raise ElaraError(f"Signup failed ({e.code}): {detail}", status_code=e.code, detail=detail)
        key = payload.get("api_key") or payload.get("key")
        if not key:
            raise ElaraError("Signup response missing api_key", detail=str(payload))
        return cls(api_key=key, timeout=timeout)

    def usage(self) -> dict:
        """Return current API key usage and quota."""
        return self._get("/v1/account/usage")

    # ── Assets / Fleet tracking ───────────────────────────────────────────────

    def assets_list(self) -> dict:
        """List all registered assets and their live-tracking limits."""
        return self._get("/v1/assets")

    def asset_create(self, name: str, asset_type: str = "vehicle") -> dict:
        """Register a new asset (vehicle, drone, robot, vessel, person)."""
        if asset_type not in ASSET_TYPES:
            raise ElaraValidationError(
                f"Invalid asset type '{asset_type}'. Allowed: {', '.join(sorted(ASSET_TYPES))}"
            )
        return self._post("/v1/assets", {"name": name, "type": asset_type})

    def asset_route(self, asset_id: str, from_: List[float], to: List[float]) -> dict:
        """Plan and attach a route to an asset."""
        return self._post(f"/v1/assets/{asset_id}/route", {"from": from_, "to": to})

    def asset_position(
        self,
        asset_id: str,
        lat: float,
        lon: float,
        battery_pct: Optional[float] = None,
        heading: Optional[float] = None,
    ) -> dict:
        """Push a live GPS position for an asset."""
        body: Dict[str, Any] = {"lat": lat, "lon": lon}
        if battery_pct is not None:
            body["battery_pct"] = battery_pct
        if heading is not None:
            body["heading"] = heading
        return self._post(f"/v1/assets/{asset_id}/position", body)

    def asset_live(self, asset_id: str) -> dict:
        """Get the live position of an asset vs its planned route."""
        return self._get(f"/v1/assets/{asset_id}/live")
