"""Constants for the Air-Fox integration."""

from datetime import timedelta
from typing import Final

DOMAIN: Final = "air_fox"
NAME: Final = "Air-Fox"
MANUFACTURER: Final = "Foxytech"

BASE_URL: Final = "https://air-fox.pl"

CONF_STATION_ID: Final = "station_id"
CONF_STATION_TYPE: Final = "station_type"
CONF_STATION_NAME: Final = "station_name"

# Only Foxytech stations deliver live data; the GIOŚ mirror on air-fox.pl is stale
# and GIOŚ already has its own core integration (`gios`).
SUPPORTED_STATION_TYPE: Final = "FOXYTECH"

DEFAULT_SCAN_INTERVAL: Final = timedelta(minutes=10)

ATTRIBUTION: Final = "Data provided by air-fox.pl"
