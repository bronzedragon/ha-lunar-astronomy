"""Ephemeris-backed reference checks; opt in using LUNAR_EPHEMERIS_DIR."""
import os
import unittest
from datetime import datetime, timezone
from pathlib import Path

DIRECTORY = os.environ.get("LUNAR_EPHEMERIS_DIR")

def utc(y, m, d):
    return datetime(y, m, d, tzinfo=timezone.utc)

@unittest.skipUnless(DIRECTORY and Path(DIRECTORY, "de440s.bsp").is_file(),
                     "Set LUNAR_EPHEMERIS_DIR to a directory with DE440s")
class TestEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from custom_components.lunar_astronomy.engine import Engine
        cls.engine = Engine(DIRECTORY)

    def test_august_2023_blue_supermoon(self):
        moons = self.engine.full_moons(utc(2023,8,1), utc(2023,9,1),
                                       42.0, "America/New_York")
        self.assertEqual(len(moons), 2)
        self.assertEqual(moons[1].instant.day, 31)  # UTC, August 30 local
        self.assertIn("blue_moon", moons[1].tags)
        self.assertIn("supermoon", moons[1].tags)

    def test_harvest_and_hunters(self):
        moons = self.engine.full_moons(utc(2023,9,1), utc(2023,11,1),
                                       42.0, "UTC")
        self.assertIn("harvest_moon", moons[0].tags)
        self.assertIn("hunters_moon", moons[1].tags)

    def test_southern_hemisphere(self):
        moons = self.engine.full_moons(utc(2023,3,1), utc(2023,5,1),
                                       -35.0, "UTC")
        self.assertIn("harvest_moon", moons[0].tags)
        self.assertIn("hunters_moon", moons[1].tags)

    def test_padding_preserves_blue(self):
        moons = self.engine.full_moons(utc(2023,8,29), utc(2023,9,1),
                                       42.0, "America/New_York")
        self.assertEqual(len(moons), 1)
        self.assertIn("blue_moon", moons[0].tags)
