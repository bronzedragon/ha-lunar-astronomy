# Lunar Astronomy

Companion to [Solar Astronomy](https://github.com/bronzedragon/ha-solar-astronomy) for Home Assistant. Native Moon supplies ordinary phases. Lunar Astronomy targets named full moons, Blue, Super, Harvest, Hunter's, locally visible lunar eclipses and locally visible total lunar eclipses.

See the [approved Matrix provider contract](https://github.com/bronzedragon/ha-matrix/blob/main/docs/lunar-astronomy.md).

## Development status
Not yet installable. Target release 0.1.0. Pure full-moon classifier implemented with synthetic unit fixtures and CI workflow. Skyfield event generation, local eclipse visibility, HA configuration, seven timestamp sensors, calendar, HACS metadata and Matrix adapter remain pending. Matrix independently controls inclusion of each event; no WLED writes from the provider.

## Tests
`python -m unittest discover -s tests -v`

The caller must supply complete padded lunations and hemisphere-appropriate autumn equinox instants. Monthly names are aliases; seasonal tags are calculated separately. Supermoon threshold is a project convention (360000 km).
