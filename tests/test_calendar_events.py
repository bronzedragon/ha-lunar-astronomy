import json
import unittest
from datetime import datetime, timedelta, timezone
from custom_components.lunar_astronomy.events import Event, moon_events
from custom_components.lunar_astronomy.moon_names import NamedMoon
from custom_components.lunar_astronomy.calendar_events import calendar_records, overlapping

class TestCalendarRecords(unittest.TestCase):
    def setUp(self):
        self.t = datetime(2026,1,1,tzinfo=timezone.utc)

    def test_moon_overlap_and_metadata(self):
        m = NamedMoon(self.t,359000,"wolf",("named_moon","blue_moon","supermoon"))
        records = calendar_records(moon_events([m]))
        self.assertEqual(len(records),1)
        self.assertEqual(records[0].end,self.t+timedelta(minutes=1))
        self.assertEqual(json.loads(records[0].description)["tags"],list(m.tags))
        self.assertIn("Blue Moon",records[0].summary)
        self.assertIn("Supermoon",records[0].summary)

    def test_eclipse_dedup_and_duration(self):
        end = self.t + timedelta(hours=3)
        attrs = {"tags":["lunar_eclipse","total_lunar_eclipse"],
                 "common_name":"Blood Moon",
                 "local_visibility_start":self.t.isoformat(),
                 "local_visibility_end":end.isoformat()}
        events = [Event("total_lunar_eclipse",self.t+timedelta(hours=1),"e",attrs),
                  Event("lunar_eclipse",self.t,"e",attrs)]
        records = calendar_records(events)
        self.assertEqual(len(records),1)
        self.assertEqual(records[0].end,end)
        self.assertEqual(len(overlapping(records,self.t+timedelta(hours=2),end)),1)
        self.assertEqual(overlapping(records,end,end+timedelta(hours=1)),[])
        self.assertEqual(overlapping(records,self.t-timedelta(hours=1),self.t),[])

    def test_history(self):
        m = NamedMoon(self.t,380000,"wolf",("named_moon",))
        records = calendar_records(moon_events([m]))
        self.assertEqual(len(overlapping(records,self.t-timedelta(days=3),
                                         self.t+timedelta(days=14))),1)
        self.assertEqual(overlapping(records,self.t+timedelta(days=1),
                                     self.t+timedelta(days=2)),[])
