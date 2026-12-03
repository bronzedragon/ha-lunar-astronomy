<p align="center"><img src="custom_components/lunar_astronomy/brand/icon@2x.png" width="128" alt="Lunar Astronomy"></p>

# Lunar Astronomy 0.1.0

Companion to [Solar Astronomy](https://github.com/bronzedragon/ha-solar-astronomy) for Home Assistant. Native Moon supplies ordinary phases. Lunar Astronomy provides astronomical event notices for [Matrix Display](https://github.com/bronzedragon/ha-matrix), without writing to WLED.

## Installation

Add this repository to HACS as a custom Integration repository, download, restart Home Assistant, and add Lunar Astronomy under Settings > Devices & services. Alternatively copy custom_components/lunar_astronomy into /config/custom_components/ and restart. First setup provisions DE440s in /config/lunar_astronomy_data; a trusted existing de440s.bsp can be copied there beforehand. Calculations use HA latitude, longitude, elevation and timezone.

## Entities

Seven timestamp sensors (prefix sensor.lunar_astronomy_next_):

- named_moon
- blue_moon
- supermoon
- harvest_moon
- hunters_moon
- lunar_eclipse
- total_lunar_eclipse

calendar.lunar_astronomy exposes full moon markers and locally visible eclipse intervals with JSON descriptions. Overlapping classifications share an event ID. The eclipse sensors report the first locally eligible instant of the relevant phase, not necessarily maximum eclipse. Totality must itself be locally visible. Minimum geometric lunar centre altitude is two apparent lunar diameters. Penumbral-only eclipses are excluded.

## Definitions and limitations

Monthly names use a North American naming convention; Harvest is nearest the local hemisphere's autumn equinox and Hunter's is the following full moon. Blue Moon is the second full moon of a local calendar month; Supermoon uses a project threshold of 360000 km geocentric distance. Full moon markers last one minute. Calendar is limited to cached predictions (at least seven days of history; three years of full moons; ten to twenty years of eclipses). Contacts use an approximate shadow model and 30-second coarse sampling with boundary refinement. Terrain, weather and refraction are not modeled. Informational use, not observational-grade prediction.

## Matrix integration

See the [provider contract](https://github.com/bronzedragon/ha-matrix/blob/main/docs/lunar-astronomy.md). Matrix independently enables named and special events and queries the calendar for advance notices. Matrix adapter is pending; the astronomy provider is implemented. HACS custom-repository packaging and bundled icons are present; default HACS catalog inclusion is not claimed.

## Tests

`python -m unittest discover -s tests -v` runs standalone tests; set LUNAR_EPHEMERIS_DIR to a directory containing de440s.bsp for ephemeris-backed tests. HACS, hassfest and astronomy CI workflows are provided. Final distribution validation and release remain pending.
