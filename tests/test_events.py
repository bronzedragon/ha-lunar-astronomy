import unittest
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from custom_components.lunar_astronomy.events import moon_events, eclipse_events, next_events
from custom_components.lunar_astronomy.moon_names import NamedMoon

class TestEvents(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026,1,1,tzinfo=timezone.utc)

    def test_overlapping_moon_tags(self):
        moon = NamedMoon(self.now,359000,"wolf",("named_moon","blue_moon","supermoon"))
        records = list(moon_events([moon]))
        self.assertEqual(len(records),3)
        self.assertEqual(len({r.event_id for r in records}),1)
        self.assertEqual(len(next_events(records,self.now)),3)
        self.assertEqual(next_events(records,self.now+timedelta(seconds=1)),{})

    def test_local_totality_distinct_timestamp(self):
        t=self.now
        e=SimpleNamespace(maximum=t+timedelta(hours=2),
            partial_start=t,partial_end=t+timedelta(hours=4),
            totality_start=t+timedelta(hours=1),totality_end=t+timedelta(hours=3),
            magnitude=1.3)
        local=SimpleNamespace(eclipse=e,visible_intervals=((t,e.partial_end),),
            totality_intervals=((e.totality_start,e.totality_end),),
            totality_visible=True,totality_fully_visible=True,visible_totality_seconds=7200)
        records=list(eclipse_events([local]))
        self.assertEqual(len(records),2)
        self.assertEqual(records[0].instant,t)
        self.assertEqual(records[1].instant,e.totality_start)
        self.assertEqual(records[0].event_id,records[1].event_id)
        local.totality_visible=False
        local.totality_fully_visible=False
        local.totality_intervals=()
        local.visible_totality_seconds=0
        records=list(eclipse_events([local]))
        self.assertEqual(len(records),1)
        self.assertEqual(records[0].attributes["local_eclipse_type"],"partial")
        self.assertEqual(records[0].attributes["eclipse_type"],"total")
