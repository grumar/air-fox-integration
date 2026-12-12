# Air-Fox for Home Assistant

[![Validate](https://github.com/grumar/air-fox-integration/actions/workflows/validate.yaml/badge.svg)](https://github.com/grumar/air-fox-integration/actions/workflows/validate.yaml)
[![hassfest](https://github.com/grumar/air-fox-integration/actions/workflows/hassfest.yaml/badge.svg)](https://github.com/grumar/air-fox-integration/actions/workflows/hassfest.yaml)
[![GitHub Release](https://img.shields.io/github/release/grumar/air-fox-integration.svg)](https://github.com/grumar/air-fox-integration/releases)

[![Otwórz to repozytorium w Marketplace w swoim Home Assistant. / Open this repository in the Marketplace of your Home Assistant.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=grumar&repository=air-fox-integration&category=integration)

**[Polski](#polski)** · **[English](#english)**

---

## Polski

Jakość powietrza ze stacji pomiarowych [Foxytech](https://air-fox.pl) (air-fox.pl): PM1, PM2.5, PM10, temperatura, wilgotność, ciśnienie i indeks jakości powietrza.

Nie potrzebujesz konta ani klucza API. Wybierasz stację z listy posortowanej według odległości od Twojego domu.

### Instalacja

**Marketplace (Home Assistant 2026.11 lub nowszy)**

Kliknij przycisk powyżej. Dopóki repozytorium nie trafi do domyślnego katalogu, dodaj je jako własne repozytorium: **Ustawienia → Marketplace → ⋮ → Custom repositories**, adres `https://github.com/grumar/air-fox-integration`, typ **Integration**.

**Ręcznie**

Pobierz `air_fox.zip` z [ostatniego wydania](https://github.com/grumar/air-fox-integration/releases/latest), rozpakuj do `custom_components/air_fox` w katalogu konfiguracji Home Assistant i uruchom Home Assistant ponownie.

### Konfiguracja

**Ustawienia → Urządzenia oraz usługi → Dodaj integrację → Air-Fox**, a potem wybierz stację. Możesz dodać kilka stacji.

Jeśli znasz numer stacji (liczba w linku do stacji na air-fox.pl), możesz go wpisać zamiast wybierać z listy.

### Encje

Każda stacja to jedno urządzenie z sensorami, o ile stacja je mierzy:

| Sensor | Jednostka |
| --- | --- |
| Indeks jakości powietrza | bardzo dobry, dobry, umiarkowany, dostateczny, zły, bardzo zły |
| PM1 | µg/m³ |
| PM2.5 | µg/m³ |
| PM10 | µg/m³ |
| Temperatura | °C |
| Wilgotność | % |
| Ciśnienie atmosferyczne | hPa |

Dane odświeżają się co 10 minut. Gdy stacja nie wysyła danych (na air-fox.pl widać „Brak danych”), jej sensory mają stan „nieznany”.

Lista zawiera tylko stacje Foxytech. Stacje GIOŚ widoczne na mapie air-fox.pl obsługuje wbudowana [integracja GIOŚ](https://www.home-assistant.io/integrations/gios/).

### Jak to działa

air-fox.pl nie ma publicznego API. Aplikacja na stronie pobiera ze strony głównej krótkotrwały token i wysyła go z każdym zapytaniem. Integracja robi to samo: odczytuje token, zapamiętuje go i pobiera nowy, gdy serwis go odrzuci. Jeśli air-fox.pl zmieni swoją stronę, integracja może przestać działać do czasu aktualizacji.

### Przejście z konfiguracji REST/scrape

Jeśli korzystałeś z sensorów `rest` z tokenem pobieranym ze strony (`#testId`), po skonfigurowaniu integracji możesz usunąć:

- sensor `scrape` z tokenem i automatyzację, która go odświeżała,
- zasób `rest` dla `api/station/...`.

Nowe encje mają inne identyfikatory, więc zaktualizuj dashboardy i automatyzacje, które używały starych.

### Zgłaszanie błędów

[Otwórz zgłoszenie](https://github.com/grumar/air-fox-integration/issues) i podaj numer stacji oraz log z debugowaniem. Możesz pisać po polsku.

---

## English

Air quality from [Foxytech](https://air-fox.pl) measuring stations in Poland (air-fox.pl): PM1, PM2.5, PM10, temperature, humidity, pressure and the air quality index.

No account or API key is needed. Pick a station from a list sorted by distance from your home.

### Installation

**Marketplace (Home Assistant 2026.11 or later)**

Use the button above. Until the repository is in the default catalog, add it as a custom repository: **Settings → Marketplace → ⋮ → Custom repositories**, URL `https://github.com/grumar/air-fox-integration`, type **Integration**.

**Manual**

Download `air_fox.zip` from the [latest release](https://github.com/grumar/air-fox-integration/releases/latest), extract it to `custom_components/air_fox` in your Home Assistant configuration folder and restart Home Assistant.

### Configuration

**Settings → Devices & services → Add integration → Air-Fox**, then choose a station. You can add several stations.

If you know the station number (the number in the station's link on air-fox.pl), you can type it instead of picking from the list.

### Entities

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

### How it works

air-fox.pl has no public API. Its web app reads a short-lived token from the home page and sends it with every request. The integration does the same: it reads the token, caches it, and fetches a new one when the service rejects it. If air-fox.pl changes its website, the integration may stop working until it is updated.

### Moving from a REST/scrape setup

If you used `rest` sensors with a token scraped from `#testId`, you can remove these after setting up the integration:

- the `scrape` sensor for the token and any automation that refreshed it,
- the `rest` resource for `api/station/...`.

The new entities have different IDs, so update dashboards and automations that used the old ones.

### Reporting issues

[Open an issue](https://github.com/grumar/air-fox-integration/issues) with the station number and a debug log.

---

<!-- ha-marketplace:exclude-start -->

## Wydawanie wersji / Releasing (maintainers)

Wersje mają format `MAJOR.MINOR.PATCH`. Tag to sama wersja (bez `v`) i zawsze jest równy polu `version` w `custom_components/air_fox/manifest.json`.
Versions follow `MAJOR.MINOR.PATCH`. The tag is the bare version (no `v`) and always equals `version` in `custom_components/air_fox/manifest.json`.

- **GitHub:** Actions → Release → Run workflow → wpisz wersję / enter the version (`1.1.0`, or `1.2.0-beta.1` for a pre-release). The workflow updates `manifest.json`, commits, tags and publishes the release with generated notes and `air_fox.zip`.
- **CLI:** set the version in `manifest.json`, commit and push, then `git tag 1.1.0 && git push origin 1.1.0`. The workflow refuses to publish if the tag and the manifest differ.

Release notes are grouped by PR labels (`breaking`, `enhancement`, `bug`, `dependencies`); see `.github/release.yml`.

<!-- ha-marketplace:exclude-end -->

## Zastrzeżenie / Disclaimer

Projekt społecznościowy, niezwiązany z Foxytech ani air-fox.pl i przez nich nieautoryzowany.
This is a community project. It is not affiliated with or endorsed by Foxytech or air-fox.pl.
