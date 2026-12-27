"""Offline tests — batch 19 (OpenVAS report #477, TheHive #470)."""
from __future__ import annotations

import unittest

from brain import openvas_integration as openvas
from brain import thehive_integration as hive

REPORT = """<?xml version="1.0"?>
<report>
  <results>
    <result>
      <name>Open SSH Server default password</name>
      <host>10.0.0.5</host>
      <port>22/tcp</port>
      <severity>9.8</severity>
      <threat>High</threat>
      <nvt oid="1.3.6.1.4.1.25623.1.0.100001">
        <name>SSH weak password</name>
      </nvt>
      <refs>
        <ref type="cve" id="CVE-2024-0001">CVE-2024-0001</ref>
      </refs>
    </result>
    <result>
      <name>TLS version 1.0</name>
      <host>10.0.0.5</host>
      <port>443/tcp</port>
      <severity>5.3</severity>
      <threat>Medium</threat>
    </result>
    <result>
      <name>Ping hosts</name>
      <host>10.0.0.6</host>
      <severity>0.0</severity>
      <threat>Log</threat>
    </result>
  </results>
</report>
"""


class OpenVasTests(unittest.TestCase):
    def test_parse(self) -> None:
        out = openvas.parse_report(REPORT)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["findings"], 3)
        self.assertEqual(out["by_level"]["critical"], 1)
        self.assertEqual(out["by_level"]["medium"], 1)
        self.assertEqual(out["by_level"]["log"], 1)
        first = out["results"][0]
        self.assertEqual(first["host"], "10.0.0.5")
        self.assertEqual(first["cves"], ["CVE-2024-0001"])
        self.assertEqual(first["oid"], "1.3.6.1.4.1.25623.1.0.100001")
        self.assertEqual(out["hosts"][0], {"host": "10.0.0.5", "findings": 2})

    def test_errors(self) -> None:
        self.assertFalse(openvas.parse_report(42)["ok"])
        self.assertFalse(openvas.parse_report("<not-xml")["ok"])


class TheHiveTests(unittest.TestCase):
    def test_payload(self) -> None:
        out = hive.alert_payload("Brute force", severity=3, source="wazuh",
                                 description="many failed logins",
                                 tags=["ssh", "bruteforce"],
                                 observables=[{"dataType": "ip", "data": "1.2.3.4"}])
        self.assertTrue(out["ok"], out)
        payload = out["payload"]
        self.assertEqual(payload["severity"], 3)
        self.assertEqual(payload["source"], "wazuh")
        self.assertEqual(payload["tags"], ["ssh", "bruteforce"])
        self.assertEqual(payload["observables"][0]["dataType"], "ip")
        self.assertEqual(payload["observables"][0]["tlp"], 2)

    def test_payload_validation(self) -> None:
        self.assertFalse(hive.alert_payload("")["ok"])
        self.assertFalse(hive.alert_payload("t", severity=9)["ok"])
        self.assertFalse(hive.alert_payload("t", severity="bad")["ok"])

    def test_normalize(self) -> None:
        rec = hive.normalize_alert({"_id": "a1", "title": "T", "severity": 4,
                                    "status": "New", "source": "oktimas",
                                    "tags": ["x"], "observables": [{}, {}]})
        self.assertEqual(rec["severity_label"], "critical")
        self.assertEqual(rec["observables"], 2)
        self.assertFalse(hive.tool_normalize("bad")["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertEqual(openvas.info()["license"], "GPL-2.0")
        self.assertEqual(hive.info()["license"], "AGPL-3.0")


if __name__ == "__main__":
    unittest.main()
