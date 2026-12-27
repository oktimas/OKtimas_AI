"""Offline tests — batch 18 (pySigma #491, YARA parser #485)."""
from __future__ import annotations

import unittest

from brain import pysigma_integration as pysigma
from brain import yara_integration as yara

SIGMA_YAML = """title: Test Rule
id: 12345678-1234-1234-1234-123456789012
status: test
level: high
logsource:
    product: windows
detection:
    selection:
        EventID: 4625
    condition: selection
"""

YARA_SRC = """rule Demo : malware test
{
    meta:
        author = "Hassan"
        score = 80
        active = true
    strings:
        $a = "powershell"
        $b = { 4D 5A }
        $c = /cmd\\.exe/i
    condition:
        $a or $b
}
"""


class PySigmaTests(unittest.TestCase):
    def test_convert(self) -> None:
        out = pysigma.convert_sigma(SIGMA_YAML, "splunk")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["target"], "splunk")
        self.assertEqual(out["count"], 1)
        self.assertEqual(out["queries"][0], "EventID=4625")

    def test_parse(self) -> None:
        out = pysigma.parse_sigma(SIGMA_YAML)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["count"], 1)
        rule = out["rules"][0]
        self.assertEqual(rule["title"], "Test Rule")
        self.assertEqual(rule["level"], "high")
        self.assertEqual(rule["status"], "test")

    def test_errors(self) -> None:
        self.assertFalse(pysigma.convert_sigma(42)["ok"])
        self.assertFalse(pysigma.convert_sigma("title: [unclosed")["ok"])
        self.assertFalse(pysigma.convert_sigma(SIGMA_YAML, target="nope")["ok"])


class YaraTests(unittest.TestCase):
    def test_parse(self) -> None:
        out = yara.parse_rules(YARA_SRC)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["count"], 1)
        rule = out["rules"][0]
        self.assertEqual(rule["name"], "Demo")
        self.assertEqual(rule["tags"], ["malware", "test"])
        self.assertEqual(rule["meta"]["author"], "Hassan")
        self.assertEqual(rule["meta"]["score"], 80)
        self.assertTrue(rule["meta"]["active"])
        kinds = {s["id"]: s["kind"] for s in rule["strings"]}
        self.assertEqual(kinds["$a"], "text")
        self.assertEqual(kinds["$b"], "hex")
        self.assertEqual(kinds["$c"], "regex")
        self.assertIn("$a or $b", rule["condition"])

    def test_summary(self) -> None:
        rules = yara.parse_rules(YARA_SRC)["rules"]
        out = yara.summarize(rules)
        self.assertEqual(out["rules"], 1)
        self.assertEqual(out["strings"], 3)
        self.assertEqual(out["with_condition"], 1)
        self.assertEqual(out["tags"][0]["tag"], "malware")

    def test_errors(self) -> None:
        self.assertFalse(yara.parse_rules(42)["ok"])
        self.assertFalse(yara.parse_rules("not yara")["ok"])
        self.assertFalse(yara.summarize("nope")["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertEqual(pysigma.info()["license"], "LGPL-2.1")
        self.assertTrue(pysigma.info()["available"])
        self.assertEqual(yara.info()["license"], "BSD-3-Clause")
        self.assertIn("install_blocked", yara.info())


if __name__ == "__main__":
    unittest.main()
