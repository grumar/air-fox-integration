# Air-Fox for Home Assistant

[![Validate](https://github.com/grumar/air-fox-integration/actions/workflows/validate.yaml/badge.svg)](https://github.com/grumar/air-fox-integration/actions/workflows/validate.yaml)
[![hassfest](https://github.com/grumar/air-fox-integration/actions/workflows/hassfest.yaml/badge.svg)](https://github.com/grumar/air-fox-integration/actions/workflows/hassfest.yaml)
[![GitHub Release](https://img.shields.io/github/release/grumar/air-fox-integration.svg)](https://github.com/grumar/air-fox-integration/releases)

Air quality from [Foxytech](https://air-fox.pl) measuring stations in Poland (air-fox.pl): PM1, PM2.5, PM10, temperature, humidity, pressure and the air quality index.

No account or API key is needed. Pick a station from a list sorted by distance from your home.

## Installation

### Marketplace (Home Assistant 2026.11 or later)

[![Open your Home Assistant instance and open this repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=grumar&repository=air-fox-integration&category=integration)

Until the repository is in the default catalog, add it as a custom repository: **Settings → Marketplace → ⋮ → Custom repositories**, URL `https://github.com/grumar/air-fox-integration`, type **Integration**.

### Manual

Copy `custom_components/air_fox` into the `custom_components` folder of your Home Assistant configuration and restart Home Assistant.

## Configuration

**Settings → Devices & services → Add integration → Air-Fox**, then choose a station. You can add several stations.

If you know the station number (the number in the station's link on air-fox.pl), you can type it instead of picking from the list.

## Entities

Each station is one device with these sensors, as far as the station reports them:

| Sensor | Unit |
| --- | --- |
| Air quality index | very good, good, moderate, sufficient, bad, very bad |
| PM1 | µg/m³ |
| PM2.5 | µg/m³ |
| PM10 | µg/m³ |
| Temperature | °C |
| Humidity | % |
| Atmospheric pressure | hPa |

Data is refreshed every 10 minutes. When a station sends no data ("Brak danych" on air-fox.pl), its sensors show as unknown.

Only Foxytech stations are offered. The GIOŚ stations shown on the air-fox.pl map are covered by the built-in [GIOŚ integration](https://www.home-assistant.io/integrations/gios/).

## How it works

air-fox.pl has no public API. Its web app reads a short-lived token from the home page and sends it with every request. The integration does the same: it reads the token, caches it, and fetches a new one when the service rejects it. If air-fox.pl changes its website, the integration may stop working until it is updated.

## Moving from a REST/scrape setup

If you used the `rest` sensors with a token scraped from `#testId`, you can remove after setting up this integration:

- the `scrape` sensor for the token and any automation that refreshed it,
- the `rest` resource for `api/station/...`.

The new entities have different IDs, so update dashboards and automations that used the old ones.

## Releasing (maintainers)

Versions follow `MAJOR.MINOR.PATCH`. The tag is the bare version (no `v`) and always equals `version` in `custom_components/air_fox/manifest.json`.

- **From GitHub:** Actions → Release → Run workflow → enter the version (e.g. `1.1.0`, or `1.2.0-beta.1` for a pre-release). The workflow updates `manifest.json`, commits, tags and publishes the release with generated notes and `air_fox.zip`.
- **From the command line:** set the version in `manifest.json`, commit and push, then `git tag 1.1.0 && git push origin 1.1.0`. The workflow refuses to publish if the tag and the manifest differ.

Release notes are grouped by PR labels (`breaking`, `enhancement`, `bug`, `dependencies`); see `.github/release.yml`.

## Disclaimer

This is a community project. It is not affiliated with or endorsed by Foxytech or air-fox.pl.
