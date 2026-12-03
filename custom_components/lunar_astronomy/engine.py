"""Skyfield full moon event generation, independent of Home Assistant."""
from datetime import timedelta
from math import isfinite
from pathlib import Path

from skyfield import almanac
from skyfield.api import Loader

from .moon_names import FullMoon, classify

EPHEMERIS = "de440s.bsp"
PADDING = timedelta(days=70)

class Engine:
    def __init__(self, directory):
        Path(directory).mkdir(parents=True, exist_ok=True)
        loader = Loader(str(directory), verbose=False)
        self.ts = loader.timescale(builtin=True)
        self.eph = loader(EPHEMERIS)

    def full_moons(self, start, end, latitude, timezone_name):
        """Return classified events in [start, end); pad before classification.

        Call in an executor. Inputs must be aware datetimes. The entire
        padded range must be within ephemeris coverage.
        """
        if start.utcoffset() is None or end.utcoffset() is None:
            raise ValueError("Aware timestamps required")
        if end <= start:
            raise ValueError("End must follow start")
        if not isfinite(latitude) or not -90 <= latitude <= 90:
            raise ValueError("Invalid latitude")
        t0 = self.ts.from_datetime(start - PADDING)
        t1 = self.ts.from_datetime(end + PADDING)
        times, codes = almanac.find_discrete(t0, t1, almanac.moon_phases(self.eph))
        moons = [
            FullMoon(t.utc_datetime(),
                     float((self.eph["moon"] - self.eph["earth"]).at(t).distance().km))
            for t, code in zip(times, codes) if int(code) == 2
        ]
        times, codes = almanac.find_discrete(t0, t1, almanac.seasons(self.eph))
        autumn_code = 2 if latitude >= 0 else 0
        autumn = [t.utc_datetime() for t, code in zip(times, codes)
                  if int(code) == autumn_code]
        return [m for m in classify(moons, autumn, timezone_name)
                if start <= m.instant < end]
