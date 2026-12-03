"""Classify full moons without Home Assistant or ephemeris dependencies."""
from dataclasses import dataclass
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from collections import defaultdict

NAMES = ("wolf", "snow", "worm", "pink", "flower", "strawberry",
         "buck", "sturgeon", "corn", "hunters", "beaver", "cold")
SUPERMOON_KM = 360_000

@dataclass(frozen=True)
class FullMoon:
    instant: datetime
    distance_km: float

@dataclass(frozen=True)
class NamedMoon:
    instant: datetime
    distance_km: float
    month_name: str
    tags: tuple[str, ...]

def classify(moons, autumn_equinoxes, timezone_name):
    """Supply padded, complete lunations around months and equinoxes.
    
    Equinoxes must be autumnal for the configured hemisphere.
    Return one record per full moon, retaining all applicable tags.
    """
    zone = ZoneInfo(timezone_name)
    ordered = sorted(moons, key=lambda m: m.instant)
    if any(m.instant.utcoffset() is None for m in ordered):
        raise ValueError("Full moon instants must be timezone-aware")
    if any(e.utcoffset() is None for e in autumn_equinoxes):
        raise ValueError("Equinox instants must be timezone-aware")
    if len({m.instant for m in ordered}) != len(ordered):
        raise ValueError("Duplicate full moon instant")
    seasonal = defaultdict(set)
    for eq in autumn_equinoxes:
        if not ordered or not ordered[0].instant <= eq <= ordered[-1].instant:
            continue
        i = min(range(len(ordered)), key=lambda i: abs(ordered[i].instant - eq))
        seasonal[i].add("harvest_moon")
        if i + 1 < len(ordered):
            seasonal[i + 1].add("hunters_moon")
    counts = defaultdict(int)
    result = []
    for i, moon in enumerate(ordered):
        local = moon.instant.astimezone(zone)
        key = local.year, local.month
        counts[key] += 1
        name = NAMES[local.month - 1]
        tags = {"named_moon", *seasonal[i]}
        if counts[key] == 2:
            tags.add("blue_moon")
        if moon.distance_km <= SUPERMOON_KM:
            tags.add("supermoon")
        result.append(NamedMoon(moon.instant.astimezone(timezone.utc),
                               moon.distance_km, name, tuple(sorted(tags))))
    return result
