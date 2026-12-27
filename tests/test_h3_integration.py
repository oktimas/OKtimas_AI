"""Offline tests — H3 (repo #576) real geospatial ops."""
from __future__ import annotations

import unittest

from brain import h3_integration as h3i

KARACHI = (24.8607, 67.0011)


class MetadataTests(unittest.TestCase):
    def test_info_honest_apache(self) -> None:
        info = h3i.info()
        self.assertEqual(info["number"], 576)
        self.assertEqual(info["repo"], "https://github.com/uber/h3")
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertTrue(info["available"])
        self.assertIn("h3_cell", info["native_tools"])
        self.assertTrue(info["offline"])

    def test_backwards_compat_alias(self) -> None:
        self.assertEqual(h3i.h3_get_info()["name"], "H3")
        self.assertTrue(h3i.is_h3_available())


class CellTests(unittest.TestCase):
    def test_cell_from_latlng_roundtrip(self) -> None:
        out = h3i.cell_from_latlng(*KARACHI, res=9)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["resolution"], 9)
        center = h3i.cell_center(out["cell"])
        self.assertTrue(center["ok"])
        self.assertAlmostEqual(center["lat"], KARACHI[0], delta=0.01)
        self.assertAlmostEqual(center["lng"], KARACHI[1], delta=0.01)

    def test_invalid_coordinates(self) -> None:
        self.assertFalse(h3i.cell_from_latlng(91, 0)["ok"])
        self.assertFalse(h3i.cell_from_latlng(0, 181)["ok"])
        self.assertFalse(h3i.cell_from_latlng("x", 0)["ok"])

    def test_resolution_clamped(self) -> None:
        out = h3i.cell_from_latlng(*KARACHI, res=99)
        self.assertEqual(out["resolution"], 15)


class NeighborTests(unittest.TestCase):
    def test_ring_sizes(self) -> None:
        cell = h3i.cell_from_latlng(*KARACHI, res=9)["cell"]
        self.assertEqual(h3i.neighbors(cell, 0)["count"], 1)
        self.assertEqual(h3i.neighbors(cell, 1)["count"], 7)
        self.assertEqual(h3i.neighbors(cell, 2)["count"], 19)

    def test_invalid_cell(self) -> None:
        self.assertFalse(h3i.neighbors("zzz", 1)["ok"])


class BoundaryTests(unittest.TestCase):
    def test_boundary_polygon(self) -> None:
        cell = h3i.cell_from_latlng(*KARACHI, res=9)["cell"]
        out = h3i.boundary(cell)
        self.assertTrue(out["ok"])
        self.assertGreaterEqual(len(out["vertices"]), 5)
        for lat, lng in out["vertices"]:
            self.assertTrue(-90 <= lat <= 90)
            self.assertTrue(-180 <= lng <= 180)

    def test_area_positive(self) -> None:
        cell = h3i.cell_from_latlng(*KARACHI, res=9)["cell"]
        out = h3i.area_km2(cell)
        self.assertTrue(out["ok"])
        self.assertGreater(out["area_km2"], 0)


class CompactTests(unittest.TestCase):
    def test_compact_ring(self) -> None:
        cell = h3i.cell_from_latlng(*KARACHI, res=9)["cell"]
        cells = h3i.neighbors(cell, 1)["cells"]
        out = h3i.compact(cells)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["input"], 7)
        self.assertLessEqual(out["count"], 7)

    def test_compact_rejects_bad(self) -> None:
        self.assertFalse(h3i.compact(["not-a-cell"])["ok"])
        empty = h3i.compact([])
        self.assertTrue(empty["ok"])
        self.assertEqual(empty["count"], 0)


class ValidateTests(unittest.TestCase):
    def test_validate(self) -> None:
        cell = h3i.cell_from_latlng(*KARACHI, res=7)["cell"]
        out = h3i.validate_cell(cell)
        self.assertTrue(out["ok"])
        self.assertEqual(out["resolution"], 7)
        self.assertFalse(h3i.validate_cell("")["ok"])
        self.assertFalse(h3i.validate_cell("xyz")["ok"])


if __name__ == "__main__":
    unittest.main()
