"""Offline tests — security batch 4 (Sigma #490, CTFd #461, OpenCTI #473)."""
from __future__ import annotations

import unittest

from brain import ctfd_integration as ctfd
from brain import opencti_integration as octi
from brain import sigma_integration as sigma

SIGMA_YAML = """title: Suspicious PowerShell
id: 11111111-1111-1111-1111-111111111111
status: test
level: high
logsource:
    product: windows
    service: powershell
detection:
    selection:
        EventID: 4104
    condition: selection
tags:
    - attack.execution
---
title: LSASS Access
id: 22222222-2222-2222-2222-222222222222
status: experimental
level: critical
logsource:
    product: windows
detection:
    selection:
        TargetImage|endswith: '\\lsass.exe'
    condition: selection
"""


class SigmaTests(unittest.TestCase):
    def test_parse_rules(self) -> None:
        out = sigma.parse_rules(SIGMA_YAML)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["count"], 2)
        first = out["rules"][0]
        self.assertEqual(first["title"], "Suspicious PowerShell")
        self.assertEqual(first["level"], "high")
        self.assertEqual(first["logsource_product"], "windows")
        self.assertTrue(first["has_condition"])
        self.assertEqual(first["tags"], ["attack.execution"])

    def test_validate(self) -> None:
        rule = sigma.parse_rules(SIGMA_YAML)["rules"][1]
        self.assertTrue(sigma.validate_rule(rule)["ok"])
        bad = {"title": "x", "id": "y", "level": "nope", "detection_keys": ["selection"],
               "has_condition": False}
        problems = sigma.validate_rule(bad)["problems"]
        self.assertTrue(any("level" in p for p in problems))
        self.assertTrue(any("condition" in p for p in problems))
        self.assertFalse(sigma.validate_rule("nope")["ok"])

    def test_summary_and_bad_yaml(self) -> None:
        rules = sigma.parse_rules(SIGMA_YAML)["rules"]
        out = sigma.summarize(rules)
        self.assertEqual(out["by_level"]["high"], 1)
        self.assertEqual(out["by_level"]["critical"], 1)
        self.assertEqual(out["by_status"]["test"], 1)
        self.assertEqual(out["by_product"]["windows"], 2)
        broken = sigma.parse_rules("title: [unclosed")
        self.assertFalse(broken["ok"])


class CtfdTests(unittest.TestCase):
    def test_api_url(self) -> None:
        out = ctfd.api_url("https://ctf.example", "/api/v1/challenges", {"state": "visible"})
        self.assertTrue(out["ok"], out)
        self.assertIn("/api/v1/challenges?state=visible", out["url"])
        self.assertFalse(ctfd.api_url("https://ctf.example", "/challenges")["ok"])
        self.assertFalse(ctfd.api_url("nope")["ok"])

    def test_challenge(self) -> None:
        rec = ctfd.normalize_challenge({"id": 1, "name": "Web 101", "category": "web",
                                        "value": 100, "solves": 42})
        self.assertEqual(rec["name"], "Web 101")
        self.assertEqual(rec["value"], 100)
        self.assertEqual(rec["solves"], 42)
        self.assertFalse(ctfd.tool_challenge("bad")["ok"])

    def test_standings(self) -> None:
        solves = [
            {"user": "a", "value": 100, "date": "2024-01-01T10:00:00Z"},
            {"user": "b", "value": 100, "date": "2024-01-01T09:00:00Z"},
            {"user": "a", "value": 50, "date": "2024-01-01T11:00:00Z"},
            {"user": "c", "value": 120, "date": "2024-01-01T12:00:00Z"},
        ]
        out = ctfd.standings(solves)
        self.assertTrue(out["ok"])
        self.assertEqual(out["standings"][0]["user"], "a")  # 150 points
        self.assertEqual(out["standings"][0]["score"], 150)
        self.assertEqual(out["standings"][1]["user"], "c")
        self.assertEqual(out["standings"][2]["user"], "b")
        self.assertEqual(out["standings"][2]["rank"], 3)


class OpenCtiTests(unittest.TestCase):
    def test_query(self) -> None:
        out = octi.graphql_query("Indicator", 10, "emotet")
        self.assertTrue(out["ok"], out)
        self.assertIn("Indicators(first: 10", out["query"])
        self.assertIn('values: ["emotet"]', out["query"])
        self.assertFalse(octi.graphql_query("NotAnEntity")["ok"])
        self.assertIn("first: 100", octi.graphql_query("Indicator", 999)["query"])

    def test_normalize(self) -> None:
        node = {"node": {"id": "ind--1", "entity_type": "Indicator", "name": "1.2.3.4",
                         "confidence": 80, "created_at": "2024-01-01T00:00:00Z"}}
        rec = octi.normalize_node(node)
        self.assertEqual(rec["name"], "1.2.3.4")
        self.assertEqual(rec["confidence"], 80)
        out = octi.normalize_edges([node, "bad"])
        self.assertEqual(out["count"], 1)


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertEqual(ctfd.info()["license"], "Apache-2.0")
        self.assertIn("NOASSERTION", octi.info()["license"])
        self.assertIn("DRL", sigma.info()["license"])


if __name__ == "__main__":
    unittest.main()
