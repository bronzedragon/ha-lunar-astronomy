"""Experimental umbral eclipse contacts and local geometric visibility."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from math import isfinite
import numpy as np
from skyfield import eclipselib
from skyfield.api import wgs84

MOON_RADIUS_KM = 1737.1
EARTH_RADIUS_KM = 6378.1366
SUN_RADIUS_KM = 696340.0
STEP_SECONDS = 30

@dataclass(frozen=True)
class Eclipse:
    maximum: datetime
    partial_start: datetime
    partial_end: datetime
    totality_start: datetime | None
    totality_end: datetime | None
    magnitude: float

@dataclass(frozen=True)
class LocalEclipse:
    eclipse: Eclipse
    visible_intervals: tuple
    totality_intervals: tuple

    @property
    def totality_visible(self):
        return bool(self.totality_intervals)

    @property
    def visible_totality_seconds(self):
        return sum((b-a).total_seconds() for a,b in self.totality_intervals)

    @property
    def totality_fully_visible(self):
        e = self.eclipse
        return bool(e.totality_start and self.totality_intervals ==
                    ((e.totality_start, e.totality_end),))

def _intervals(start, end, evaluate, step=STEP_SECONDS):
    """Find positive-duration intervals with margin >= 0.

    Vectorized coarse sampling and subsecond bisection of transitions.
    Very short excursions between samples can be missed.
    """
    n = max(1, int(np.ceil((end-start).total_seconds()/step)))
    dates = [start+(end-start)*i/n for i in range(n+1)]
    flags = np.asarray(evaluate(dates)) >= 0
    result = []
    opened = start if flags[0] else None
    for i in range(n):
        if flags[i] == flags[i+1]:
            continue
        a,b = dates[i],dates[i+1]
        left = bool(flags[i])
        while (b-a).total_seconds() > 0.5:
            m = a+(b-a)/2
            if bool(evaluate([m])[0] >= 0) == left:
                a = m
            else:
                b = m
        crossing = a+(b-a)/2
        if left:
            if opened is not None and crossing > opened:
                result.append((opened,crossing))
            opened = None
        else:
            opened = crossing
    if opened is not None and end > opened:
        result.append((opened,end))
    return tuple(result)

def _shadow_margin(engine, dates, total):
    # Geocentric instantaneous vectors and Danjon shadow enlargement.
    # Matches Skyfield's small-angle shadow model approximately.
    t = engine.ts.from_datetimes(dates)
    earth = engine.eph["earth"]
    sun = (engine.eph["sun"]-earth).at(t).position.km
    moon = (engine.eph["moon"]-earth).at(t).position.km
    ds = np.linalg.norm(sun,axis=0)
    dm = np.linalg.norm(moon,axis=0)
    axis = -sun/ds
    separation = np.arctan2(np.linalg.norm(np.cross(axis.T,moon.T),axis=1),
                            np.sum(axis*moon,axis=0))
    umbra = 1.01*EARTH_RADIUS_KM/dm + (EARTH_RADIUS_KM-SUN_RADIUS_KM)/ds
    radius = np.arcsin(MOON_RADIUS_KM/dm)
    return umbra + (-radius if total else radius) - separation

def global_eclipses(engine, start, end):
    """Return umbral events with maximum in [start,end); padded search."""
    if start.utcoffset() is None or end.utcoffset() is None or end <= start:
        raise ValueError("Require ordered aware timestamps")
    pad = timedelta(days=2)
    times,codes,details = eclipselib.lunar_eclipses(
        engine.ts.from_datetime(start-pad),engine.ts.from_datetime(end+pad),engine.eph)
    events = []
    for i,(t,code) in enumerate(zip(times,codes)):
        maximum = t.utc_datetime()
        if int(code)==0 or not start <= maximum < end:
            continue
        lo,hi = maximum-timedelta(hours=6),maximum+timedelta(hours=6)
        partial = _intervals(lo,hi,lambda dates: _shadow_margin(engine,dates,False))
        total = _intervals(lo,hi,lambda dates: _shadow_margin(engine,dates,True)) if int(code)==2 else ()
        if len(partial)!=1 or (int(code)==2 and len(total)!=1):
            raise RuntimeError("Unable to resolve eclipse contacts")
        u1,u4 = partial[0]
        u2,u3 = total[0] if total else (None,None)
        if not u1 < maximum < u4 or (u2 is not None and not u1 < u2 < maximum < u3 < u4):
            raise RuntimeError("Invalid eclipse contact ordering")
        events.append(Eclipse(maximum,u1,u4,u2,u3,float(details["umbral_magnitude"][i])))
    return events

def local_eclipses(engine, events, latitude, longitude, elevation=0):
    """Filter using geometric lunar-centre altitude >= two angular diameters."""
    if not all(map(isfinite,(latitude,longitude,elevation))) or not -90<=latitude<=90 or not -180<=longitude<=180:
        raise ValueError("Invalid observer coordinates")
    observer = engine.eph["earth"] + wgs84.latlon(latitude,longitude,elevation_m=elevation)
    def margin(dates):
        t = engine.ts.from_datetimes(dates)
        alt,_,distance = observer.at(t).observe(engine.eph["moon"]).apparent().altaz()
        threshold = np.degrees(4*np.arcsin(MOON_RADIUS_KM/distance.km))
        return alt.degrees-threshold
    result = []
    for e in events:
        visible = _intervals(e.partial_start,e.partial_end,margin)
        if not visible:
            continue
        total = _intervals(e.totality_start,e.totality_end,margin) if e.totality_start else ()
        result.append(LocalEclipse(e,visible,total))
    return result
