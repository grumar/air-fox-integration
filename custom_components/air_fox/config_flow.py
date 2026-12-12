"""Config flow for Air-Fox."""

from __future__ import annotations

import logging
from math import asin, cos, radians, sin, sqrt
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .api import AirFoxClient, AirFoxError, Station, StationData
from .const import (
    CONF_STATION_ID,
    CONF_STATION_NAME,
    CONF_STATION_TYPE,
    DOMAIN,
    SUPPORTED_STATION_TYPE,
)

_LOGGER = logging.getLogger(__name__)

CONF_STATION = "station"


def _distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in kilometres."""
    dlat, dlon = radians(lat2 - lat1), radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return 6371 * 2 * asin(sqrt(a))


def _parse_station_key(value: str) -> tuple[int, str]:
    """Accept ``1394``, ``1394,FOXYTECH`` or a list value and return (id, type)."""
    station_id, _, station_type = value.strip().partition(",")
    return int(station_id.strip()), (station_type.strip() or SUPPORTED_STATION_TYPE)


def _title(data: StationData) -> str:
    place = ", ".join(part for part in (data.city, data.street) if part)
    return f"{place} ({data.name})" if place else data.name


class AirFoxConfigFlow(ConfigFlow, domain=DOMAIN):
    """Let the user pick an Air-Fox station."""

    VERSION = 1

    def __init__(self) -> None:
        self._stations: list[Station] = []

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Choose a station, nearest first."""
        errors: dict[str, str] = {}
        client = AirFoxClient(async_get_clientsession(self.hass))

        if user_input is not None:
            try:
                station_id, station_type = _parse_station_key(user_input[CONF_STATION])
            except ValueError:
                errors[CONF_STATION] = "invalid_station"
            else:
                await self.async_set_unique_id(f"{station_id},{station_type}")
                self._abort_if_unique_id_configured()
                try:
                    data = await client.async_get_station(station_id, station_type)
                except AirFoxError as err:
                    _LOGGER.debug("Cannot fetch station %s: %s", station_id, err)
                    errors["base"] = "cannot_connect"
                else:
                    return self.async_create_entry(
                        title=_title(data),
                        data={
                            CONF_STATION_ID: station_id,
                            CONF_STATION_TYPE: station_type,
                            CONF_STATION_NAME: data.name,
                        },
                    )

        if not self._stations:
            try:
                stations = await client.async_get_stations()
            except AirFoxError as err:
                _LOGGER.debug("Cannot fetch station list: %s", err)
                return self.async_abort(reason="cannot_connect")
            self._stations = [s for s in stations if s.type == SUPPORTED_STATION_TYPE]
            if not self._stations:
                return self.async_abort(reason="no_stations")

        home_lat, home_lon = self.hass.config.latitude, self.hass.config.longitude

        def distance(station: Station) -> float:
            if station.latitude is None or station.longitude is None:
                return float("inf")
            return _distance_km(home_lat, home_lon, station.latitude, station.longitude)

        ordered = sorted(self._stations, key=lambda s: (distance(s), s.name))
        options: list[SelectOptionDict] = []
        for station in ordered:
            dist = distance(station)
            label = f"{station.name} (#{station.id})"
            if dist != float("inf"):
                label += f" · {dist:.1f} km"
            if station.quality_index:
                label += f" · {station.quality_index}"
            options.append(SelectOptionDict(value=station.key, label=label))

        schema = vol.Schema(
            {
                vol.Required(CONF_STATION, default=options[0]["value"]): SelectSelector(
                    SelectSelectorConfig(
                        options=options,
                        mode=SelectSelectorMode.DROPDOWN,
                        custom_value=True,
                    )
                )
            }
        )
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(schema, user_input),
            errors=errors,
        )
