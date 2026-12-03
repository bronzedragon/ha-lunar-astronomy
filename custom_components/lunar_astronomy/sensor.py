"""Seven timestamp entities; no ordinary phase duplication."""
from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.helpers.device_registry import DeviceInfo, DeviceEntryType
from .const import DOMAIN, SENSOR_KEYS

NAMES = {
    "named_moon": "Next Named Moon", "blue_moon": "Next Blue Moon",
    "supermoon": "Next Supermoon", "harvest_moon": "Next Harvest Moon",
    "hunters_moon": "Next Hunter's Moon", "lunar_eclipse": "Next Lunar Eclipse",
    "total_lunar_eclipse": "Next Total Lunar Eclipse",
}

async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(LunarSensor(entry, key) for key in SENSOR_KEYS)

class LunarSensor(CoordinatorEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_has_entity_name = True
    _attr_icon = "mdi:moon-full"

    def __init__(self, entry, key):
        super().__init__(entry.runtime_data)
        self.key = key
        self._attr_name = NAMES[key]
        self._attr_unique_id = f"{entry.entry_id}_next_{key}"
        self._attr_suggested_object_id = f"lunar_astronomy_next_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)}, name="Lunar Astronomy",
            entry_type=DeviceEntryType.SERVICE, manufacturer="Lunar Astronomy")
        if key == "lunar_eclipse":
            self._attr_icon = "mdi:moon-waning-crescent"

    @property
    def native_value(self):
        event = self.coordinator.data.get(self.key)
        return event.instant if event else None

    @property
    def extra_state_attributes(self):
        event = self.coordinator.data.get(self.key)
        return event.attributes if event else {}
