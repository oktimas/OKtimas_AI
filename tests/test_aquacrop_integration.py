"""Offline tests — AquaCrop-OSPy (repo #59): real simulation."""
from __future__ import annotations

import unittest

from brain import aquacrop_integration as ac


class MetadataTests(unittest.TestCase):
    def test_info_apache(self) -> None:
        info = ac.info()
        self.assertEqual(info["number"], 59)
        self.assertEqual(info["repo"], "https://github.com/aquacropos/aquacrop")
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertTrue(info["available"])
        self.assertIn("aquacrop_simulate", info["native_tools"])


class SimulationTests(unittest.TestCase):
    def test_real_simulation(self) -> None:
        out = ac.simulate("Wheat", "SandyLoam", days=150)
        self.assertTrue(out["ok"], out)
        self.assertGreaterEqual(out["seasons"], 1)
        harvest = out["harvests"][0]
        self.assertEqual(harvest["crop"], "Wheat")
        self.assertTrue(harvest["harvest_date"])
        self.assertGreaterEqual(harvest["dry_yield_t_ha"], 0)
        self.assertEqual(out["weather_source"], "synthetic-profile")

    def test_rain_flag_is_recorded(self) -> None:
        # one lighter simulation: rain changes the reported scenario honestly
        out = ac.simulate("Wheat", "SandyLoam", days=150, rain_mm=6, et_mm=4)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["weather_source"], "synthetic-profile")
        for harvest in out["harvests"]:
            self.assertGreaterEqual(harvest["dry_yield_t_ha"], 0)

    def test_caller_weather(self) -> None:
        weather = [{"min_temp": 12, "max_temp": 26, "rain_mm": 2, "et_mm": 3}
                   for _ in range(150)]
        out = ac.simulate("Maize", "SandyLoam", days=150, weather=weather)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["weather_source"], "caller")

    def test_validation(self) -> None:
        self.assertFalse(ac.simulate(days=5)["ok"])
        self.assertFalse(ac.simulate(days=999)["ok"])
        self.assertFalse(ac.simulate(days="abc")["ok"])
        self.assertFalse(ac.simulate(days=60, planting="2024/01/01")["ok"])
        self.assertFalse(ac.simulate(days=60, min_temp=40, max_temp=20)["ok"])
        self.assertFalse(ac.simulate(days=60, weather=["bad"] * 60)["ok"])
        self.assertFalse(ac.simulate(days=60, weather=[{}] * 10)["ok"])

    def test_bad_crop_name_is_structured(self) -> None:
        out = ac.simulate("NotARealCrop", "SandyLoam", days=60)
        self.assertFalse(out["ok"])
        self.assertIn("error", out)


class ToolTests(unittest.TestCase):
    def test_tools(self) -> None:
        self.assertTrue(ac.tool_simulate(days=150)["ok"])
        self.assertEqual(ac.tool_info()["name"], "AquaCrop-OSPy")


if __name__ == "__main__":
    unittest.main()
