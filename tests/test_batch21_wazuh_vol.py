"""Offline tests — batch 21 (Wazuh ruleset #502, Volatility3 #484)."""
from __future__ import annotations

import json
import unittest

from brain import volatility_integration as vol
from brain import wazuh_ruleset_integration as wrules

RULESET = """<group name="syslog,sshd,">
  <rule id="5710" level="12">
    <if_sid>5700</if_sid>
    <match>illegal user|invalid user</match>
    <description>SSHD brute force trying to get access to the system.</description>
  </rule>
  <rule id="5711" level="7">
    <if_sid>5700,5710</if_sid>
    <description>SSHD authentication failed.</description>
  </rule>
  <rule id="5712" level="3">
    <decoded_as>sshd</decoded_as>
    <description>SSHD info.</description>
  </rule>
</group>
"""

PSLIST = {"columns": ["PID", "PPID", "ImageFileName"], "rows": [
    {"PID": 4, "PPID": 0, "ImageFileName": "System"},
    {"PID": 1200, "PPID": 4, "ImageFileName": "svchost.exe"},
    {"PID": 2250, "PPID": 1200, "ImageFileName": "svchost.exe"},
    {"PID": 3300, "PPID": 1200, "ImageFileName": "powershell.exe"},
]}

TREE = {"__children": [
    {"PID": 4, "PPID": 0, "ImageFileName": "System"},
    {"__children": [
        {"PID": 99, "PPID": 4, "ImageFileName": "cmd.exe"},
    ]},
]}


class WazuhRulesetTests(unittest.TestCase):
    def test_parse(self) -> None:
        out = wrules.parse_ruleset(RULESET)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["count"], 3)
        first = out["rules"][0]
        self.assertEqual(first["id"], "5710")
        self.assertEqual(first["level"], 12)
        self.assertEqual(first["if_sid"], ["5700"])
        self.assertIn("brute force", first["description"])
        self.assertEqual(out["rules"][1]["if_sid"], ["5700", "5710"])

    def test_summary_and_find(self) -> None:
        rules = wrules.parse_ruleset(RULESET)["rules"]
        out = wrules.summary(rules)
        self.assertEqual(out["rules"], 3)
        self.assertEqual(out["critical"], 1)
        self.assertEqual(wrules.find(rules, "5711")["rule"]["level"], 7)
        self.assertFalse(wrules.find(rules, "9999")["ok"])

    def test_errors(self) -> None:
        self.assertFalse(wrules.parse_ruleset(42)["ok"])
        self.assertFalse(wrules.parse_ruleset("<group/>")["ok"])
        self.assertFalse(wrules.summary("nope")["ok"])


class VolatilityTests(unittest.TestCase):
    def test_parse_columns_rows(self) -> None:
        out = vol.parse_json(json.dumps(PSLIST))
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["count"], 4)
        self.assertEqual(out["rows"][1]["name"], "svchost.exe")
        self.assertEqual(out["rows"][1]["pid"], 1200)

    def test_parse_children_tree(self) -> None:
        out = vol.parse_json(TREE)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["count"], 2)
        self.assertEqual(out["rows"][1]["name"], "cmd.exe")

    def test_process_summary(self) -> None:
        out = vol.process_summary(PSLIST)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["processes"], 4)
        self.assertEqual(out["roots"], 1)
        self.assertEqual(out["top_names"][0], {"name": "svchost.exe", "count": 2})

    def test_errors(self) -> None:
        self.assertFalse(vol.parse_json("nope")["ok"])
        self.assertFalse(vol.process_summary("bad")["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertIn("none declared", wrules.info()["license"])
        self.assertIn("NOASSERTION", vol.info()["license"])


if __name__ == "__main__":
    unittest.main()
