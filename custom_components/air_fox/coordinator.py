"""Data update coordinator for Air-Fox."""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import AirFoxClient, AirFoxError, StationData
from .const import CONF_STATION_ID, CONF_STATION_TYPE, DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)

type AirFoxConfigEntry = ConfigEntry[AirFoxCoordinator]


class AirFoxCoordinator(DataUpdateCoordinator[StationData]):
    """Fetches the data of one station."""

    config_entry: AirFoxConfigEntry

    def __init__(
        self, hass: HomeAssistant, entry: AirFoxConfigEntry, client: AirFoxClient
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN} {entry.data[CONF_STATION_ID]}",
            update_interval=DEFAULT_SCAN_INTERVAL,
        )
        self.client = client
        self.station_id: int = entry.data[CONF_STATION_ID]
        self.station_type: str = entry.data[CONF_STATION_TYPE]

    async def _async_update_data(self) -> StationData:
        try:
            return await self.client.async_get_station(
                self.station_id, self.station_type
            )
        except AirFoxError as err:
            raise UpdateFailed(str(err)) from err
