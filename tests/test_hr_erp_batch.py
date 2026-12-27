"""Offline tests — HR/ERP batch 8 (Kimai #1, Snipe-IT #44)."""
from __future__ import annotations

import unittest

from brain import kimai_integration as kimai
from brain import snipeit_integration as snipe

KIMAI_CSV = (
    "Date,Duration,User,Customer,Project,Activity,Description\n"
    "2024-01-01,01:30:00,hassan,ACME,Website,Development,API work\n"
    "2024-01-02,00:45:00,hassan,ACME,Website,Meetings,Sync\n"
    "2024-01-02,02:00:00,hassan,Initech,App,Development,Feature\n"
)

ASSETS = [
    {"id": 1, "asset_tag": "A-001", "name": "Laptop", "model": {"name": "ThinkPad"},
     "status_label": {"name": "Ready to Deploy"}, "warranty_expires": {"date": "2024-01-01"}},
    {"id": 2, "asset_tag": "A-002", "name": "Phone", "warranty_expires": "2024-02-10"},
    {"id": 3, "asset_tag": "A-003", "name": "Monitor", "warranty_expires": "2025-12-31"},
    {"id": 4, "asset_tag": "A-004", "name": "Dock"},
]


class KimaiTests(unittest.TestCase):
    def test_parse(self) -> None:
        out = kimai.parse_timesheets_csv(KIMAI_CSV)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["count"], 3)
        self.assertEqual(out["total_seconds"], 5400 + 2700 + 7200)
        self.assertAlmostEqual(out["total_hours"], 4.25, places=2)
        self.assertEqual(out["rows"][0]["project"], "Website")
        self.assertEqual(out["rows"][0]["duration_seconds"], 5400)

    def test_totals(self) -> None:
        rows = kimai.parse_timesheets_csv(KIMAI_CSV)["rows"]
        by_project = kimai.totals(rows, "project")
        self.assertEqual(by_project["totals"][0], {"value": "Website", "seconds": 8100, "hours": 2.25})
        by_activity = kimai.totals(rows, "activity")
        self.assertEqual(by_activity["totals"][0]["value"], "Development")
        self.assertEqual(by_activity["totals"][0]["seconds"], 12600)
        self.assertFalse(kimai.totals(rows, "nope")["ok"])

    def test_errors_and_url(self) -> None:
        self.assertFalse(kimai.parse_timesheets_csv("a,b\n1,2\n")["ok"])
        self.assertFalse(kimai.parse_timesheets_csv(None)["ok"])
        out = kimai.api_url("https://kimai.example", "/api/timesheets", {"user": "hassan"})
        self.assertIn("/api/timesheets?user=hassan", out["url"])
        self.assertFalse(kimai.api_url("nope")["ok"])


class SnipeTests(unittest.TestCase):
    def test_payload(self) -> None:
        out = snipe.asset_payload("A-100", "MacBook", model_id=3, serial="SN1",
                                  purchase_date="2024-01-15", warranty_months=24)
        self.assertTrue(out["ok"], out)
        payload = out["payload"]
        self.assertEqual(payload["asset_tag"], "A-100")
        self.assertEqual(payload["model_id"], 3)
        self.assertEqual(payload["purchase_date"], "2024-01-15")
        self.assertEqual(payload["warranty_months"], 24)

    def test_payload_validation(self) -> None:
        self.assertFalse(snipe.asset_payload("", "x", 1)["ok"])
        self.assertFalse(snipe.asset_payload("t", "", 1)["ok"])
        self.assertFalse(snipe.asset_payload("t", "n", "bad")["ok"])
        self.assertFalse(snipe.asset_payload("t", "n", 1, purchase_date="2024/01/01")["ok"])

    def test_normalize(self) -> None:
        rec = snipe.normalize_asset(ASSETS[0])
        self.assertEqual(rec["asset_tag"], "A-001")
        self.assertEqual(rec["model"], "ThinkPad")
        self.assertEqual(rec["warranty_expires"], "2024-01-01")
        self.assertFalse(snipe.tool_asset("bad")["ok"])

    def test_warranty(self) -> None:
        out = snipe.warranty_summary(ASSETS, now="2024-01-15", days=30)
        self.assertEqual(out["expired"], 1)     # 2024-01-01
        self.assertEqual(out["expiring"], 1)    # 2024-02-10
        self.assertEqual(out["active"], 1)      # 2025-12-31
        self.assertEqual(out["missing"], 1)     # no date
        self.assertEqual(out["expiring_soon"][0]["asset_tag"], "A-002")

    def test_url(self) -> None:
        self.assertTrue(snipe.api_url("https://assets.example")["ok"])
        self.assertFalse(snipe.api_url("https://assets.example", "/hardware")["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertEqual(kimai.info()["license"], "AGPL-3.0")
        self.assertEqual(snipe.info()["license"], "AGPL-3.0")


if __name__ == "__main__":
    unittest.main()
