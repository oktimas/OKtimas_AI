"""Offline tests — energy batch 7 (Power Grid Model #293, OpenEMS #291)."""
from __future__ import annotations

import unittest

from brain import openems_integration as ems
from brain import power_grid_model_integration as pgm

NODES = [{"id": 1, "u_rated": 10500}, {"id": 2, "u_rated": 10500},
         {"id": 3, "u_rated": 10500}]
LINES = [{"id": 4, "from_node": 1, "to_node": 2, "r1": 0.25, "x1": 0.2},
         {"id": 5, "from_node": 2, "to_node": 3, "r1": 0.25, "x1": 0.2}]
SOURCE = {"node": 1, "u_ref": 1.0}
LOADS = [{"node": 3, "p": 1_000_000, "q": 200_000}]


class PowerGridModelTests(unittest.TestCase):
    def test_real_load_flow(self) -> None:
        out = pgm.load_flow(NODES, LINES, SOURCE, LOADS)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["nodes"], 3)
        self.assertEqual(out["lines"], 2)
        # source node should be ~rated voltage, downstream lower
        self.assertAlmostEqual(out["voltage_pu"][0], 1.0, delta=0.001)
        self.assertLess(out["voltage_pu"][-1], out["voltage_pu"][0])
        self.assertGreater(out["min_voltage_pu"], 0.95)
        self.assertGreater(out["line_p_from_w"][0], 900_000)
        self.assertLess(out["line_p_from_w"][0], 1_100_000)

    def test_validation(self) -> None:
        self.assertFalse(pgm.load_flow([], LINES, SOURCE, LOADS)["ok"])
        bad_lines = [{"from_node": 1, "to_node": 99}]
        self.assertFalse(pgm.load_flow(NODES, bad_lines, SOURCE, LOADS)["ok"])
        bad_loads = [{"node": 99, "p": 1}]
        self.assertFalse(pgm.load_flow(NODES, LINES, SOURCE, bad_loads)["ok"])
        self.assertFalse(pgm.load_flow(NODES, LINES, {"node": 99}, LOADS)["ok"])

    def test_no_lines(self) -> None:
        out = pgm.load_flow([{"id": 1, "u_rated": 400}], [], {"node": 1}, [])
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["lines"], 0)


class OpenEmsTests(unittest.TestCase):
    def test_request(self) -> None:
        out = ems.request("getEdgeConfig", {"foo": "bar"}, request_id=7)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["payload"]["jsonrpc"], "2.0")
        self.assertEqual(out["payload"]["id"], 7)
        self.assertEqual(out["payload"]["params"], {"foo": "bar"})
        self.assertFalse(ems.request("notAMethod")["ok"])
        self.assertFalse(ems.request("getEdgeConfig", params=[])["ok"])

    def test_channel(self) -> None:
        self.assertEqual(ems.channel_address("ess0", "Soc")["address"], "ess0/Soc")
        self.assertFalse(ems.channel_address("bad name", "Soc")["ok"])
        self.assertFalse(ems.channel_address("ess0", "Soc;drop")["ok"])

    def test_config_summary(self) -> None:
        cfg = {"components": [
            {"componentId": "ess0", "factoryId": "Ess.Generic", "alias": "Battery",
             "properties": {"enabled": True}},
            {"componentId": "meter0", "factoryId": "Meter.Grid", "properties": {"enabled": False}},
        ]}
        out = ems.summarize_config(cfg)
        self.assertTrue(out["ok"])
        self.assertEqual(out["count"], 2)
        self.assertEqual(out["components"][0]["component_id"], "ess0")
        self.assertFalse(out["components"][1]["enabled"])
        self.assertFalse(ems.summarize_config("not json")["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertEqual(pgm.info()["license"], "MPL-2.0")
        self.assertTrue(pgm.info()["available"])
        self.assertEqual(ems.info()["license"], "AGPL-3.0")


if __name__ == "__main__":
    unittest.main()
