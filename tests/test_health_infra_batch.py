"""Offline tests — health/infra batch 6 (CodeCarbon #290, DHIS2 #371, SORMAS #361)."""
from __future__ import annotations

import unittest

from brain import codecarbon_integration as cc
from brain import dhis2_integration as dhis2
from brain import sormas_integration as sormas

CSV = (
    "timestamp,project_name,run_id,duration,emissions,energy_consumed,country_name,"
    "country_iso_code,region,gpu_model,cpu_model\n"
    "2024-01-01T00:00:00,proj_a,run1,10,0.5,1.0,Pakistan,PAK,,,\n"
    "2024-01-02T00:00:00,proj_a,run2,20,1.25,2.5,Pakistan,PAK,,NVIDIA A100,\n"
    "2024-01-03T00:00:00,proj_b,run3,5,0.2,0.4,India,IND,,\n"
)

CASES = [
    {"uuid": "c1", "disease": "COVID-19", "caseClassification": "CONFIRMED",
     "outcome": "RECOVERED", "region": {"caption": "Sindh"}, "district": {"caption": "Karachi"},
     "reportDate": "2024-01-05T10:00:00", "person": {"firstName": "Ali", "lastName": "Khan"}},
    {"uuid": "c2", "disease": "COVID-19", "caseClassification": "SUSPECT",
     "outcome": "PENDING", "region": {"caption": "Punjab"}, "reportDate": "2024-01-06"},
    {"uuid": "c3", "disease": "Cholera", "caseClassification": "CONFIRMED",
     "outcome": "DECEASED", "region": {"caption": "Sindh"}, "reportDate": "2024-01-07"},
]


class CodeCarbonTests(unittest.TestCase):
    def test_math(self) -> None:
        out = cc.emissions_kg(1, 500)
        self.assertTrue(out["ok"])
        self.assertAlmostEqual(out["emissions_kg"], 0.5, places=9)
        self.assertAlmostEqual(out["emissions_g"], 500.0, places=6)
        self.assertFalse(cc.emissions_kg(-1, 500)["ok"])
        self.assertFalse(cc.emissions_kg("x", 500)["ok"])

    def test_parse(self) -> None:
        out = cc.parse_emissions_csv(CSV)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["count"], 3)
        self.assertEqual(out["runs"][0]["project"], "proj_a")
        self.assertAlmostEqual(out["runs"][1]["energy_kwh"], 2.5)
        self.assertEqual(out["runs"][1]["gpu_model"], "NVIDIA A100")

    def test_parse_errors(self) -> None:
        self.assertFalse(cc.parse_emissions_csv("a,b\n1,2\n")["ok"])
        self.assertFalse(cc.parse_emissions_csv(None)["ok"])

    def test_summary(self) -> None:
        runs = cc.parse_emissions_csv(CSV)["runs"]
        out = cc.summarize(runs)
        self.assertEqual(out["runs"], 3)
        self.assertAlmostEqual(out["total_emissions_kg"], 1.95, places=6)
        self.assertEqual(out["by_project"][0]["project"], "proj_a")
        self.assertAlmostEqual(out["by_project"][0]["emissions_kg"], 1.75, places=6)


class Dhis2Tests(unittest.TestCase):
    def test_payload(self) -> None:
        out = dhis2.data_value_set("ds1", "202401", "OU1",
                                   [{"dataElement": "de1", "value": 10}])
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["payload"]["dataSet"], "ds1")
        self.assertEqual(out["payload"]["dataValues"][0]["value"], "10")
        self.assertEqual(out["endpoint"], "/api/dataValueSets")

    def test_payload_validation(self) -> None:
        self.assertFalse(dhis2.data_value_set("", "202401", "OU1", [{"dataElement": "d", "value": 1}])["ok"])
        self.assertFalse(dhis2.data_value_set("ds", "2024-01", "OU1", [{"dataElement": "d", "value": 1}])["ok"])
        self.assertFalse(dhis2.data_value_set("ds", "202401", "", [{"dataElement": "d", "value": 1}])["ok"])
        self.assertFalse(dhis2.data_value_set("ds", "202401", "OU", [])["ok"])
        self.assertFalse(dhis2.data_value_set("ds", "202401", "OU", [{"value": 1}])["ok"])

    def test_url(self) -> None:
        out = dhis2.analytics_url("https://dhis.example", "de1;de2")
        self.assertTrue(out["ok"], out)
        self.assertIn("/api/analytics.json?", out["url"])
        self.assertIn("dx%3Ade1%3Bde2", out["url"])
        self.assertFalse(dhis2.analytics_url("nope", "dx")["ok"])


class SormasTests(unittest.TestCase):
    def test_normalize(self) -> None:
        rec = sormas.normalize_case(CASES[0])
        self.assertEqual(rec["disease"], "COVID-19")
        self.assertEqual(rec["region"], "Sindh")
        self.assertEqual(rec["district"], "Karachi")
        self.assertEqual(rec["person"], "Ali Khan")
        self.assertEqual(rec["report_date"], "2024-01-05")
        self.assertFalse(sormas.tool_case("bad")["ok"])

    def test_summary(self) -> None:
        out = sormas.epi_summary(CASES)
        self.assertEqual(out["total"], 3)
        self.assertEqual(out["by_disease"][0], {"value": "COVID-19", "count": 2})
        self.assertEqual(out["by_region"][0], {"value": "Sindh", "count": 2})
        self.assertEqual(out["by_classification"][0], {"value": "CONFIRMED", "count": 2})
        self.assertFalse(sormas.epi_summary("nope")["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertEqual(cc.info()["license"], "MIT")
        self.assertEqual(dhis2.info()["license"], "BSD-3-Clause")
        self.assertEqual(sormas.info()["license"], "GPL-3.0")


if __name__ == "__main__":
    unittest.main()
