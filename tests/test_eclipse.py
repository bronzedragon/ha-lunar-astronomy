"""NASA 2025 reference contacts and local visibility regression checks."""
import os
import unittest
from datetime import datetime, timezone, timedelta
from pathlib import Path

DIRECTORY = os.environ.get("LUNAR_EPHEMERIS_DIR")

def utc(y,m,d,h=0,minute=0):
    return datetime(y,m,d,h,minute,tzinfo=timezone.utc)

@unittest.skipUnless(DIRECTORY and Path(DIRECTORY,"de440s.bsp").is_file(),
                     "DE440s required")
class TestEclipses(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from custom_components.lunar_astronomy.engine import Engine
        from custom_components.lunar_astronomy.eclipse import global_eclipses
        cls.engine = Engine(DIRECTORY)
        cls.events = global_eclipses(cls.engine,utc(2025,1,1),utc(2026,1,1))

    def test_catalog_contacts(self):
        # https://eclipse.gsfc.nasa.gov/OH/OH2025.html
        self.assertEqual(len(self.events),2)
        for event,month,day,contacts in [
            (self.events[0],3,14,[(5,10),(6,26),(6,59),(7,31),(8,48)]),
            (self.events[1],9,7,[(16,27),(17,31),(18,12),(18,53),(19,56)])
        ]:
            actual = (event.partial_start,event.totality_start,event.maximum,
                      event.totality_end,event.partial_end)
            for value,(h,m) in zip(actual,contacts):
                self.assertLess(abs(value-utc(2025,month,day,h,m)),timedelta(minutes=3))

    def test_new_york(self):
        from custom_components.lunar_astronomy.eclipse import local_eclipses
        result = local_eclipses(self.engine,self.events,40.71,-74.01)
        self.assertEqual(len(result),1)
        self.assertTrue(result[0].totality_visible)
        self.assertTrue(result[0].totality_fully_visible)

    def test_india(self):
        from custom_components.lunar_astronomy.eclipse import local_eclipses
        result = local_eclipses(self.engine,self.events,28.61,77.21)
        self.assertEqual(len(result),1)
        self.assertTrue(result[0].totality_visible)
        self.assertGreater(result[0].visible_totality_seconds,3600)

    def test_partial_only_location(self):
        from custom_components.lunar_astronomy.eclipse import local_eclipses
        # On equator, scan longitudes near the March moonset boundary.
        results = [local_eclipses(self.engine,self.events[:1],0,lon)
                   for lon in range(-30,1,5)]
        self.assertTrue(any(r and not r[0].totality_visible for r in results))

    def test_visibility_transition(self):
        from custom_components.lunar_astronomy.eclipse import _intervals
        start=utc(2025,1,1)
        end=start+timedelta(minutes=10)
        intervals=_intervals(start,end,lambda dates:[
            (d-start).total_seconds()-123 for d in dates])
        self.assertEqual(len(intervals),1)
        self.assertLess(abs((intervals[0][0]-start).total_seconds()-123),0.5)
        self.assertEqual(intervals[0][1],end)
