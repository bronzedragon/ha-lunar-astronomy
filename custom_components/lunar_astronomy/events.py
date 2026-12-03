"""Pure event selection and JSON-safe metadata."""
from dataclasses import dataclass
from datetime import datetime

@dataclass(frozen=True)
class Event:
    key: str
    instant: datetime
    event_id: str
    attributes: dict

def moon_events(moons):
    for moon in moons:
        tags = list(moon.tags)
        name = {"hunters": "Hunter's"}.get(moon.month_name, moon.month_name.title()) + " Moon"
        if "harvest_moon" in tags:
            name = "Harvest Moon"
        elif "hunters_moon" in tags:
            name = "Hunter's Moon"
        event_id = "full_moon:" + moon.instant.isoformat()
        attrs = {"event_id": event_id, "name": name, "name_key": moon.month_name,
                 "tags": tags, "distance_km": round(moon.distance_km, 1)}
        for tag in tags:
            yield Event(tag, moon.instant, event_id, attrs)

def eclipse_events(eclipses):
    for local in eclipses:
        e = local.eclipse
        event_id = "lunar_eclipse:" + e.maximum.isoformat()
        def iso(value):
            return value.isoformat() if value is not None else None
        def intervals(values):
            return [[iso(a), iso(b)] for a,b in values]
        tags = ["lunar_eclipse"]
        if local.totality_visible:
            tags.append("total_lunar_eclipse")
        attrs = {
            "event_id": event_id, "tags": tags,
            "eclipse_type": "total" if e.totality_start else "partial",
            "local_eclipse_type": "total" if local.totality_visible else "partial",
            "common_name": "Blood Moon" if local.totality_visible else "Lunar Eclipse",
            "maximum_eclipse": iso(e.maximum),
            "partial_start": iso(e.partial_start), "partial_end": iso(e.partial_end),
            "totality_start": iso(e.totality_start), "totality_end": iso(e.totality_end),
            "local_visibility_start": iso(local.visible_intervals[0][0]),
            "local_visibility_end": iso(local.visible_intervals[-1][1]),
            "visible_intervals": intervals(local.visible_intervals),
            "totality_intervals": intervals(local.totality_intervals),
            "totality_visible": local.totality_visible,
            "totality_fully_visible": local.totality_fully_visible,
            "visible_totality_seconds": round(local.visible_totality_seconds),
            "umbral_magnitude": e.magnitude,
            "minimum_altitude_rule": "two apparent lunar diameters",
        }
        yield Event("lunar_eclipse", local.visible_intervals[0][0], event_id, attrs)
        if local.totality_visible:
            yield Event("total_lunar_eclipse", local.totality_intervals[0][0], event_id, attrs)

def next_events(events, now):
    result = {}
    for event in sorted(events, key=lambda event: event.instant):
        if event.instant >= now:
            result.setdefault(event.key, event)
    return result
