"""Lunar Astronomy Home Assistant integration."""
from homeassistant.const import Platform
from homeassistant.exceptions import ConfigEntryNotReady

PLATFORMS = [Platform.SENSOR]

async def async_setup_entry(hass, entry):
    from .engine import Engine
    from .coordinator import LunarCoordinator
    try:
        engine = await hass.async_add_executor_job(
            Engine, hass.config.path("lunar_astronomy_data"))
    except Exception as err:
        raise ConfigEntryNotReady(f"Unable to initialize lunar ephemeris: {err}") from err
    coordinator = LunarCoordinator(hass, entry, engine)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True

async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
