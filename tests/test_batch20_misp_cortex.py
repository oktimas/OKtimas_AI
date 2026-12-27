"""Offline tests — batch 20 (MISP #472, Cortex #471)."""
from __future__ import annotations

import unittest

from brain import cortex_integration as cortex
from brain import misp_integration as misp

EVENTS = [
    {"Event": {"uuid": "e-1", "info": "Emotet wave", "date": "2024-01-10",
               "threat_level_id": 1, "published": True,
               "Org": {"name": "ORGX"},
               "Tag": [{"name": "malware:emotet"}],
               "Attribute": [
                   {"type": "ip-dst", "value": "198.51.100.7", "category": "Network activity"},
                   {"type": "domain", "value": "evil.example", "category": "Network activity"},
                   {"type": "md5", "value": "d41d8cd98f00b204e9800998ecf8427e",
                    "category": "Payload delivery"},
               ]}},
    {"Event": {"uuid": "e-2", "info": "Phish", "threat_level_id": 2, "published": False,
               "Attribute": [{"type": "domain", "value": "phish.example",
                              "category": "Network activity"}]}},
    {"uuid": "e-3", "info": "Flat event", "Attribute": []},
]

REPORT = {
    "id": "r1",
    "status": "Success",
    "analyzer": {"name": "VirusTotal_GetReport"},
    "taxonomies": [
        {"namespace": "VT", "level": "malicious", "value": "12/70", "predicate": "Detection"},
        {"namespace": "VT", "level": "info", "value": "emotet", "predicate": "Family"},
    ],
    "summary": {"up": 1, "down": 0, "taxonomies": 2},
}


class MispTests(unittest.TestCase):
    def test_normalize_event(self) -> None:
        rec = misp.normalize_event(EVENTS[0])
        self.assertEqual(rec["uuid"], "e-1")
        self.assertEqual(rec["threat_level"], "high")
        self.assertTrue(rec["published"])
        self.assertEqual(rec["attributes"], 3)
        self.assertEqual(rec["tags"], ["malware:emotet"])
        self.assertEqual(rec["org"], "ORGX")

    def test_flat_event(self) -> None:
        rec = misp.normalize_event(EVENTS[2])
        self.assertEqual(rec["uuid"], "e-3")
        self.assertEqual(rec["attributes"], 0)

    def test_attribute_summary(self) -> None:
        out = misp.attribute_summary(EVENTS)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["attributes"], 4)
        self.assertEqual(out["by_type"][0], {"value": "domain", "count": 2})
        types = {row["value"] for row in out["by_type"]}
        self.assertIn("ip-dst", types)
        self.assertIn("md5", types)
        self.assertEqual(out["by_category"][0]["value"], "Network activity")

    def test_errors(self) -> None:
        self.assertFalse(misp.tool_event("bad")["ok"])
        self.assertFalse(misp.attribute_summary("nope")["ok"])


class CortexTests(unittest.TestCase):
    def test_analyze_payload(self) -> None:
        out = cortex.analyze_payload("ip", "198.51.100.7", analyzer_id="VT_GetReport")
        self.assertTrue(out["ok"], out)
        payload = out["payload"]
        self.assertEqual(payload["dataType"], "ip")
        self.assertEqual(payload["tlp"], 2)
        self.assertEqual(payload["analyzerId"], "VT_GetReport")
        self.assertIn("/api/analyzer/VT_GetReport/run", out["endpoint"])

    def test_analyze_validation(self) -> None:
        self.assertFalse(cortex.analyze_payload("nope", "x")["ok"])
        self.assertFalse(cortex.analyze_payload("ip", "")["ok"])
        self.assertFalse(cortex.analyze_payload("ip", "x", tlp=9)["ok"])

    def test_normalize_report(self) -> None:
        rec = cortex.normalize_report(REPORT)
        self.assertEqual(rec["analyzer"], "VirusTotal_GetReport")
        self.assertEqual(rec["levels"]["malicious"], 1)
        self.assertEqual(rec["levels"]["info"], 1)
        self.assertEqual(rec["summary_up"], 1)
        self.assertEqual(rec["taxonomies"][0]["namespace"], "VT")
        self.assertFalse(cortex.tool_report("bad")["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertEqual(misp.info()["license"], "AGPL-3.0")
        self.assertEqual(cortex.info()["license"], "AGPL-3.0")


if __name__ == "__main__":
    unittest.main()
