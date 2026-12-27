"""Offline tests — geopy (repo #587) integration."""
from __future__ import annotations

import unittest

from brain import geopy_integration as geo

KARACHI = (24.8607, 67.0011)


class MetadataTests(unittest.TestCase):
    def test_info_mit(self) -> None:
        info = geo.info()
        self.assertEqual(info["number"], 587)
        self.assertEqual(info["repo"], "https://github.com/geopy/geopy")
        self.assertEqual(info["license"], "MIT")
        self.assertTrue(info["available"])
        self.assertIn("geo_distance", info["native_tools"])
        self.assertIn("oktimas", info["user_agent"].lower())


class PointTests(unittest.TestCase):
    def test_valid(self) -> None:
        out = geo.validate_point(*KARACHI)
        self.assertTrue(out["ok"])
        self.assertAlmostEqual(out["lat"], 24.8607)

    def test_invalid(self) -> None:
        self.assertFalse(geo.validate_point(91, 0)["ok"])
        self.assertFalse(geo.validate_point(0, -181)["ok"])
        self.assertFalse(geo.validate_point("abc", 0)["ok"])


class DistanceTests(unittest.TestCase):
    def test_short_geodesic(self) -> None:
        # ~0.05 degrees longitude at Karachi's latitude is ~5 km
        out = geo.distance(KARACHI, (24.8607, 67.0511))
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["mode"], "geodesic")
        self.assertAlmostEqual(out["km"], 5.05, delta=0.15)
        self.assertGreater(out["miles"], 3.0)

    def test_great_circle_mode(self) -> None:
        out = geo.distance(KARACHI, (24.8607, 67.0511), mode="great_circle")
        self.assertTrue(out["ok"])
        self.assertEqual(out["mode"], "great_circle")
        self.assertAlmostEqual(out["km"], 5.05, delta=0.2)

    def test_known_city_pair(self) -> None:
        # Karachi -> Lahore is about 1,020-1,030 km (geodesic)
        out = geo.distance(KARACHI, (31.5204, 74.3587))
        self.assertTrue(out["ok"])
        self.assertAlmostEqual(out["km"], 1024, delta=40)

    def test_bad_inputs(self) -> None:
        self.assertFalse(geo.distance("a", KARACHI)["ok"])
        self.assertFalse(geo.distance(KARACHI, (91, 0))["ok"])
        self.assertFalse(geo.distance(KARACHI, KARACHI, mode="warp")["ok"])


class DestinationTests(unittest.TestCase):
    def test_north_move(self) -> None:
        out = geo.destination(*KARACHI, 0, 10)
        self.assertTrue(out["ok"], out)
        self.assertGreater(out["lat"], KARACHI[0])
        self.assertAlmostEqual(out["lng"], KARACHI[1], delta=0.02)

    def test_bad_distance(self) -> None:
        self.assertFalse(geo.destination(*KARACHI, 0, -5)["ok"])


class FakeGeocoder:
    def __init__(self, location=None):
        self.location = location
        self.calls = []

    def geocode(self, query):
        self.calls.append(("geocode", query))
        return self.location

    def reverse(self, point):
        self.calls.append(("reverse", point))
        return self.location


class FakeLocation:
    def __init__(self, address, lat, lng):
        self.address = address
        self.latitude = lat
        self.longitude = lng


class NetworkGateTests(unittest.TestCase):
    def test_geocode_requires_network(self) -> None:
        out = geo.geocode("Karachi")
        self.assertFalse(out["ok"])
        self.assertIn("allow_network=True", out["error"])

    def test_reverse_requires_network(self) -> None:
        out = geo.reverse(*KARACHI)
        self.assertFalse(out["ok"])
        self.assertIn("allow_network=True", out["error"])

    def test_short_query(self) -> None:
        self.assertFalse(geo.geocode("x", allow_network=True)["ok"])

    def test_geocode_with_fake(self) -> None:
        fake = FakeGeocoder(FakeLocation("Karachi, Pakistan", 24.86, 67.0))
        out = geo.geocode("Karachi", allow_network=True, geocoder=fake)
        self.assertTrue(out["ok"])
        self.assertTrue(out["found"])
        self.assertEqual(out["address"], "Karachi, Pakistan")
        self.assertEqual(fake.calls[0], ("geocode", "Karachi"))

    def test_geocode_not_found_is_ok(self) -> None:
        out = geo.geocode("Nowhere", allow_network=True, geocoder=FakeGeocoder(None))
        self.assertTrue(out["ok"])
        self.assertFalse(out["found"])

    def test_reverse_with_fake(self) -> None:
        fake = FakeGeocoder(FakeLocation("Somewhere", 24.86, 67.0))
        out = geo.reverse(24.8607, 67.0011, allow_network=True, geocoder=fake)
        self.assertTrue(out["ok"])
        self.assertEqual(out["address"], "Somewhere")


class ToolTests(unittest.TestCase):
    def test_tools(self) -> None:
        self.assertTrue(geo.tool_distance(KARACHI, KARACHI)["ok"])
        self.assertTrue(geo.tool_point(*KARACHI)["ok"])
        self.assertFalse(geo.tool_geocode("Karachi")["ok"])
        self.assertEqual(geo.tool_info()["name"], "geopy")


if __name__ == "__main__":
    unittest.main()
