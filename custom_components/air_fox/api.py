"""Small async client for the air-fox.pl web API.

air-fox.pl has no public API keys. The web app embeds a short-lived bearer token
(``DD.MM.YYYY_<sha256>``) in a hidden ``<input id="testId">`` on its home page and
sends it with every API call. This client scrapes that token, caches it and
fetches a new one when the API answers 401.

This module deliberately does not import Home Assistant so it can be tested alone.
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
import re
from typing import Any

import aiohttp

DEFAULT_BASE_URL = "https://air-fox.pl"
REQUEST_TIMEOUT = aiohttp.ClientTimeout(total=20)
NO_DATA = "Brak danych"

_TOKEN_RE = re.compile(
    r"<input[^>]*\bvalue=\"([^\"]+)\"[^>]*\bid=\"testId\""
    r"|<input[^>]*\bid=\"testId\"[^>]*\bvalue=\"([^\"]+)\"",
    re.IGNORECASE,
)


class AirFoxError(Exception):
    """Base error for the Air-Fox client."""


class AirFoxConnectionError(AirFoxError):
    """The service could not be reached or returned an unexpected answer."""


class AirFoxAuthError(AirFoxError):
    """The API rejected the token even after fetching a fresh one."""


@dataclass(slots=True)
class Station:
    """A measuring station as listed on the map."""

    id: int
    type: str
    name: str
    latitude: float | None
    longitude: float | None
    quality_index: str | None

    @property
    def key(self) -> str:
        """Identifier used by the API: ``<id>,<type>``."""
        return f"{self.id},{self.type}"


@dataclass(slots=True)
class Measurement:
    """Latest value of one sensor of a station."""

    key: str
    value: float | None
    measured_at: str | None


@dataclass(slots=True)
class StationData:
    """Current state of one station."""

    id: int
    type: str
    name: str
    city: str | None
    street: str | None
    latitude: float | None
    longitude: float | None
    quality_index: str | None
    quality_index_date: str | None
    measurements: dict[str, Measurement] = field(default_factory=dict)


def _to_float(value: Any) -> float | None:
    if value is None or value == NO_DATA or value == "":
        return None
    try:
        return float(str(value).replace(",", "."))
    except ValueError:
        return None


def _clean(value: Any) -> str | None:
    if value is None:
        return None
    value = str(value).strip()
    return None if value in ("", NO_DATA) else value


def parse_station(payload: dict[str, Any]) -> StationData:
    """Turn the JSON of ``/api/station/<id>,<type>`` into a StationData."""
    measurements: dict[str, Measurement] = {}
    for sensor in payload.get("sensors") or []:
        data = sensor.get("data") or {}
        key = data.get("key")
        if not key:
            continue
        measurements[key] = Measurement(
            key=key,
            value=_to_float(data.get("valueOfLastMeasurement")),
            measured_at=_clean(data.get("dateOfLastMeasurement")),
        )
    index = payload.get("qualityIndex") or {}
    return StationData(
        id=int(payload["id"]),
        type=str(payload["type"]),
        name=str(payload.get("stationName") or payload["id"]),
        city=_clean(payload.get("city")),
        street=_clean(payload.get("addressStreet")),
        latitude=payload.get("gegrLat"),
        longitude=payload.get("gegrLon"),
        quality_index=_clean(index.get("indexLevelName")),
        quality_index_date=_clean(index.get("stSourceDataDate")),
        measurements=measurements,
    )


class AirFoxClient:
    """Client for air-fox.pl."""

    def __init__(
        self, session: aiohttp.ClientSession, base_url: str = DEFAULT_BASE_URL
    ) -> None:
        self._session = session
        self._base_url = base_url.rstrip("/")
        self._token: str | None = None
        self._token_lock = asyncio.Lock()

    async def _fetch_token(self) -> str:
        try:
            async with self._session.get(
                f"{self._base_url}/", timeout=REQUEST_TIMEOUT
            ) as resp:
                resp.raise_for_status()
                html = await resp.text()
        except (aiohttp.ClientError, TimeoutError) as err:
            raise AirFoxConnectionError(f"Cannot load air-fox.pl: {err}") from err
        match = _TOKEN_RE.search(html)
        token = match and (match.group(1) or match.group(2))
        if not token:
            raise AirFoxConnectionError("Token not found on the air-fox.pl home page")
        return token

    async def _ensure_token(self, stale: str | None = None) -> str:
        async with self._token_lock:
            # Another call may have refreshed it while we waited for the lock.
            if self._token is None or self._token == stale:
                self._token = await self._fetch_token()
            return self._token

    async def _get_json(self, path: str) -> Any:
        token = await self._ensure_token()
        for attempt in range(2):
            try:
                async with self._session.get(
                    f"{self._base_url}/{path.lstrip('/')}",
                    headers={"Authorization": f"Bearer {token}"},
                    timeout=REQUEST_TIMEOUT,
                ) as resp:
                    if resp.status == 401:
                        if attempt == 0:
                            token = await self._ensure_token(stale=token)
                            continue
                        raise AirFoxAuthError("air-fox.pl rejected a fresh token")
                    resp.raise_for_status()
                    return await resp.json(content_type=None)
            except (aiohttp.ClientError, TimeoutError, ValueError) as err:
                raise AirFoxConnectionError(f"Request to {path} failed: {err}") from err
        raise AirFoxAuthError("air-fox.pl rejected a fresh token")

    async def async_get_stations(self) -> list[Station]:
        """Return all stations shown on the air-fox.pl map."""
        payload = await self._get_json("api/MapsMarker")
        stations: list[Station] = []
        for item in payload or []:
            try:
                stations.append(
                    Station(
                        id=int(item["id"]),
                        type=str(item["type"]),
                        name=str(item.get("stationName") or item["id"]).strip(),
                        latitude=item.get("gegrLat"),
                        longitude=item.get("gegrLon"),
                        quality_index=_clean(
                            (item.get("qualityIndex") or {}).get("indexLevelName")
                        ),
                    )
                )
            except (KeyError, TypeError, ValueError):
                continue
        return stations

    async def async_get_station(self, station_id: int, station_type: str) -> StationData:
        """Return the latest data of one station."""
        payload = await self._get_json(f"api/station/{station_id},{station_type}")
        if not isinstance(payload, dict) or "id" not in payload:
            raise AirFoxConnectionError(f"Unexpected answer for station {station_id}")
        return parse_station(payload)
