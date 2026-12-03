import unittest
from datetime import datetime
from custom_components.lunar_astronomy.moon_names import FullMoon, classify

def dt(s):
    return datetime.fromisoformat(s)

class TestClassification(unittest.TestCase):
    def test_local_month_and_overlap(self):
        moons = [FullMoon(dt("2026-10-02T01:00:00+00:00"), 370000),
                 FullMoon(dt("2026-10-31T01:00:00+00:00"), 359000)]
        result = classify(moons, [], "America/New_York")
        self.assertIn("blue_moon", result[1].tags)
        self.assertIn("supermoon", result[1].tags)
        self.assertEqual(result[1].month_name, "hunters")
    def test_seasonal(self):
        moons = [FullMoon(dt("2026-09-01T00:00:00+00:00"), 370000),
                 FullMoon(dt("2026-09-30T00:00:00+00:00"), 370000),
                 FullMoon(dt("2026-10-29T00:00:00+00:00"), 370000)]
        result = classify(moons, [dt("2026-09-22T00:00:00+00:00")], "UTC")
        self.assertIn("harvest_moon", result[1].tags)
        self.assertIn("hunters_moon", result[2].tags)
    def test_timezone_boundary(self):
        result = classify([FullMoon(dt("2026-02-01T01:00:00+00:00"), 370000)], [], "America/New_York")
        self.assertEqual(result[0].month_name, "wolf")

if __name__ == "__main__":
    unittest.main()
