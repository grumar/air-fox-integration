"""Sensors for Air-Fox stations."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
import logging

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    CONCENTRATION_MICROGRAMS_PER_CUBIC_METER,
    PERCENTAGE,
    UnitOfPressure,
    UnitOfTemperature,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .api import StationData
from .const import ATTRIBUTION, BASE_URL, DOMAIN, MANUFACTURER
from .coordinator import AirFoxConfigEntry, AirFoxCoordinator

_LOGGER = logging.getLogger(__name__)

PARALLEL_UPDATES = 0

# Polish index names used by air-fox.pl (same scale as GIOŚ) -> enum options.
QUALITY_INDEX_MAP: dict[str, str] = {
    "bardzo dobry": "very_good",
    "dobry": "good",
    "umiarkowany": "moderate",
    "dostateczny": "sufficient",
    "zły": "bad",
    "zly": "bad",
    "bardzo zły": "very_bad",
    "bardzo zly": "very_bad",
}
QUALITY_INDEX_OPTIONS = list(dict.fromkeys(QUALITY_INDEX_MAP.values()))


@dataclass(frozen=True, kw_only=True)
class AirFoxSensorDescription(SensorEntityDescription):
    """Describes an Air-Fox sensor."""

    value_fn: Callable[[StationData], float | str | None]


def _measurement(api_key: str) -> Callable[[StationData], float | None]:
    def value(data: StationData) -> float | None:
        item = data.measurements.get(api_key)
        return item.value if item else None

    return value


def _quality_index(data: StationData) -> str | None:
    if data.quality_index is None:
        return None
    option = QUALITY_INDEX_MAP.get(data.quality_index.strip().lower())
    if option is None:
        _LOGGER.debug("Unknown air quality index %r", data.quality_index)
    return option


# Keyed by the `key` air-fox.pl returns for each sensor.
MEASUREMENT_SENSORS: dict[str, AirFoxSensorDescription] = {
    "PM2.5": AirFoxSensorDescription(
        key="pm25",
        device_class=SensorDeviceClass.PM25,
        native_unit_of_measurement=CONCENTRATION_MICROGRAMS_PER_CUBIC_METER,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_measurement("PM2.5"),
    ),
    "PM10": AirFoxSensorDescription(
        key="pm10",
        device_class=SensorDeviceClass.PM10,
        native_unit_of_measurement=CONCENTRATION_MICROGRAMS_PER_CUBIC_METER,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_measurement("PM10"),
    ),
    "PM1.0": AirFoxSensorDescription(
        key="pm1",
        device_class=SensorDeviceClass.PM1,
        native_unit_of_measurement=CONCENTRATION_MICROGRAMS_PER_CUBIC_METER,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_measurement("PM1.0"),
    ),
    "Temp": AirFoxSensorDescription(
        key="temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_measurement("Temp"),
    ),
    "Hum": AirFoxSensorDescription(
        key="humidity",
        device_class=SensorDeviceClass.HUMIDITY,
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_measurement("Hum"),
    ),
    "Press": AirFoxSensorDescription(
        key="pressure",
        device_class=SensorDeviceClass.ATMOSPHERIC_PRESSURE,
        native_unit_of_measurement=UnitOfPressure.HPA,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_measurement("Press"),
    ),
}

QUALITY_INDEX_SENSOR = AirFoxSensorDescription(
    key="quality_index",
    translation_key="quality_index",
    device_class=SensorDeviceClass.ENUM,
    options=QUALITY_INDEX_OPTIONS,
    value_fn=_quality_index,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: AirFoxConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Create sensors for the measurements the station reports."""
    coordinator = entry.runtime_data
    descriptions = [QUALITY_INDEX_SENSOR] + [
        description
        for api_key, description in MEASUREMENT_SENSORS.items()
        if api_key in coordinator.data.measurements
    ]
    async_add_entities(AirFoxSensor(coordinator, d) for d in descriptions)


class AirFoxSensor(CoordinatorEntity[AirFoxCoordinator], SensorEntity):
    """One value of an Air-Fox station."""

    _attr_attribution = ATTRIBUTION
    _attr_has_entity_name = True
    entity_description: AirFoxSensorDescription

    def __init__(
        self, coordinator: AirFoxCoordinator, description: AirFoxSensorDescription
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        entry = coordinator.config_entry
        self._attr_unique_id = f"{entry.unique_id}_{description.key}"
        data = coordinator.data
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, str(entry.unique_id))},
            name=entry.title,
            manufacturer=MANUFACTURER,
            model=data.type.title(),
            serial_number=data.name,
            configuration_url=BASE_URL,
        )

    @property
    def native_value(self) -> float | str | None:
        """Return the current value."""
        return self.entity_description.value_fn(self.coordinator.data)
