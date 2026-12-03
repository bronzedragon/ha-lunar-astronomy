"""Calendar projection of cached sensor event records."""
from dataclasses import dataclass
from datetime import datetime, timedelta
import json

@dataclass(frozen=True)
class CalendarRecord:
    event_id: str
    start: datetime
    end: datetime
    summary: str
    description: str

def calendar_records(events):
    """One calendar record per full moon or eclipse, not per sensor tag."""
    unique = {}
    for event in sorted(events, key=lambda e: e.instant):
        if event.event_id in unique:
            continue
        attrs = event.attributes
        tags = attrs["tags"]
        if "lunar_eclipse" in tags:
            start = datetime.fromisoformat(attrs["local_visibility_start"])
            end = datetime.fromisoformat(attrs["local_visibility_end"])
            summary = attrs["common_name"]
        else:
            start = event.instant
            end = start + timedelta(minutes=1)
            summary = attrs["name"]
            if "blue_moon" in tags:
                summary += " / Blue Moon"
            if "supermoon" in tags:
                summary += " / Supermoon"
        unique[event.event_id] = CalendarRecord(
            event.event_id, start, end, summary,
            json.dumps(attrs, sort_keys=True))
    return sorted(unique.values(), key=lambda record: record.start)

def overlapping(records, start, end):
    """HA calendar queries use half-open intervals."""
    if end <= start:
        return []
    return [record for record in records
            if record.start < end and record.end > start]
