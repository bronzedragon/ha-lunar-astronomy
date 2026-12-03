"""Read-only Lunar Astronomy calendar."""
from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.helpers.device_registry import DeviceInfo, DeviceEntryType
from homeassistant.util import dt as dt_util
from .const import DOMAIN
from .calendar_events import calendar_records, overlapping

async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([LunarCalendar(entry)])

def _convert(record):
    return CalendarEvent(start=record.start, end=record.end,
                         summary=record.summary, description=record.description,
                         uid=record.event_id)

class LunarCalendar(CoordinatorEntity, CalendarEntity):
    _attr_name = "Lunar Astronomy"
    _attr_icon = "mdi:moon-full"
    _attr_suggested_object_id = "lunar_astronomy"

    def __init__(self, entry):
        super().__init__(entry.runtime_data)
        self._attr_unique_id = f"{entry.entry_id}_calendar"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)}, name="Lunar Astronomy",
            entry_type=DeviceEntryType.SERVICE, manufacturer="Lunar Astronomy")

    def _records(self):
        return calendar_records((*self.coordinator.moons, *self.coordinator.eclipses))

    @property
    def event(self):
        now = dt_util.utcnow()
        return next((_convert(r) for r in self._records() if r.end > now), None)

    async def async_get_events(self, hass, start_date, end_date):
        return [_convert(r) for r in overlapping(self._records(), start_date, end_date)]
