"""Executor-backed event caches and current sensor selections."""
import logging
from datetime import timedelta
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util
from .const import DOMAIN
from .eclipse import global_eclipses, local_eclipses
from .events import moon_events, eclipse_events, next_events

_LOGGER = logging.getLogger(__name__)

class LunarCoordinator(DataUpdateCoordinator):
    def __init__(self, hass, entry, engine):
        super().__init__(hass, _LOGGER, name=DOMAIN, config_entry=entry,
                         update_interval=timedelta(minutes=1))
        self.engine = engine
        self.moons = ()
        self.eclipses = ()
        self.moon_key = self.eclipse_key = None
        self.moon_until = self.eclipse_until = None

    def _calculate_eclipses(self, now, key):
        # Search in chunks, expanding only when no future local totality exists.
        start = now - timedelta(days=7)
        events = []
        limit = now + timedelta(days=3653)
        hard_limit = min(now + timedelta(days=7305),
                         now.replace(year=2149, month=1, day=1))
        limit = min(limit, hard_limit)
        while start < limit:
            end = min(start + timedelta(days=366), limit)
            events.extend(local_eclipses(self.engine,
                global_eclipses(self.engine, start, end), *key))
            start = end
            if start == limit and limit < hard_limit and not any(
                e.totality_visible and e.totality_intervals[0][0] >= now for e in events
            ):
                limit = min(limit + timedelta(days=1827), hard_limit)
        return tuple(eclipse_events(events))

    async def _async_update_data(self):
        now = dt_util.utcnow()
        cfg = self.hass.config
        moon_key = (cfg.latitude, cfg.time_zone)
        eclipse_key = (cfg.latitude, cfg.longitude, cfg.elevation)
        try:
            if self.moon_key != moon_key or self.moon_until is None or now >= self.moon_until:
                moons = await self.hass.async_add_executor_job(
                    self.engine.full_moons, now-timedelta(days=7),
                    now+timedelta(days=1096), *moon_key)
                self.moons = tuple(moon_events(moons))
                self.moon_key = moon_key
                self.moon_until = now + timedelta(days=1)
            if self.eclipse_key != eclipse_key or self.eclipse_until is None or now >= self.eclipse_until:
                self.eclipses = await self.hass.async_add_executor_job(
                    self._calculate_eclipses, now, eclipse_key)
                self.eclipse_key = eclipse_key
                self.eclipse_until = now + timedelta(days=30)
        except Exception as err:
            raise UpdateFailed(f"Lunar calculations failed: {err}") from err
        return next_events((*self.moons, *self.eclipses), now)
