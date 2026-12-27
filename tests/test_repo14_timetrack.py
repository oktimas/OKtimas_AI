# -*- coding: utf-8 -*-
"""Batch-14 time-tracking layer — repos #5/#6/#7 offline contract tests.

No network: har test sirf request building, licence facts aur safety gates
check karta hai (repo convention: koi live call nahi).
"""
from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import repo_client_engine as engine  # noqa: E402
from brain import repo14_005_aw_webui as webui  # noqa: E402
from brain import repo14_006_aw_server as awserver  # noqa: E402
from brain import repo14_007_wakatime as wakatime  # noqa: E402
from brain import repo14_services as services  # noqa: E402


class ActivityWatchLicenseTests(unittest.TestCase):
    """Card ne GPL-3.0 kaha tha; upstream MPL-2.0 hai — ye test wo sach pin karta hai."""

    def test_both_activitywatch_modules_declare_mpl_20(self):
        self.assertEqual(webui.LICENSE, "MPL-2.0")
        self.assertEqual(awserver.LICENSE, "MPL-2.0")
        self.assertEqual(webui.SERVICE["license"], "MPL-2.0")
        self.assertEqual(awserver.SERVICE["license"], "MPL-2.0")

    def test_info_records_the_correction(self):
        for mod in (webui, awserver):
            facts = mod.info()
            self.assertIn("license_correction", facts)
            self.assertIn("MPL-2.0", facts["license_correction"])
            self.assertFalse(facts["upstream_code_copied"])

    def test_clean_room_both_point_to_localhost(self):
        for mod in (webui, awserver):
            self.assertTrue(mod.SERVICE["base_url"].startswith("http://localhost"))
            self.assertEqual(mod.SERVICE["auth"], "none")


class ActivityWatchRequestTests(unittest.TestCase):
    def test_bucket_id_is_url_encoded_into_the_path(self):
        out = engine.build_request(awserver.SERVICE, "bucket_events",
                                   params={"bucket_id": "aw-watcher-window_host/1"})
        self.assertTrue(out["ok"], out)
        self.assertIn("/buckets/aw-watcher-window_host%2F1/events", out["request"]["url"])
        self.assertIn("limit=100", out["request"]["url"])

    def test_limit_default_is_not_dropped_when_params_given(self):
        out = engine.build_request(awserver.SERVICE, "bucket_events",
                                   params={"bucket_id": "b1", "limit": 5})
        self.assertIn("limit=5", out["request"]["url"])

    def test_delete_bucket_is_a_flagged_write(self):
        out = engine.build_request(awserver.SERVICE, "delete_bucket",
                                   params={"bucket_id": "b1"})
        self.assertTrue(out["ok"], out)
        self.assertTrue(out["request"]["write"])
        self.assertEqual(out["request"]["method"], "DELETE")

    def test_query_is_post_and_flagged(self):
        for mod in (webui, awserver):
            out = engine.build_request(mod.SERVICE, "query", body={"query": []})
            self.assertTrue(out["ok"], out)
            self.assertEqual(out["request"]["method"], "POST")
            self.assertTrue(out["request"]["write"])
            self.assertEqual(out["request"]["headers"]["Content-Type"],
                             "application/json")

    def test_plan_splits_reads_from_writes(self):
        plan = awserver.plan()
        self.assertTrue(plan["ok"])
        self.assertIn("insert_events", plan["writes"])
        self.assertIn("buckets", plan["reads"])
        self.assertNotIn("buckets", plan["writes"])

    def test_base_url_can_be_overridden(self):
        out = engine.build_request(awserver.SERVICE, "info",
                                   base_url="http://127.0.0.1:5610/api/0")
        self.assertEqual(out["request"]["url"], "http://127.0.0.1:5610/api/0/info")


class WakaTimeTests(unittest.TestCase):
    def test_license_is_bsd_3_clause(self):
        self.assertEqual(wakatime.LICENSE, "BSD-3-Clause")
        self.assertEqual(wakatime.info()["license"], "BSD-3-Clause")

    def test_api_key_goes_into_query_not_headers(self):
        out = engine.build_request(wakatime.SERVICE, "current_user",
                                   token="waka-secret-key")
        self.assertTrue(out["ok"], out)
        self.assertIn("api_key=waka-secret-key", out["request"]["url"])
        self.assertNotIn("Authorization", out["request"]["headers"])

    def test_missing_key_is_refused(self):
        out = engine.build_request(wakatime.SERVICE, "current_user")
        self.assertFalse(out["ok"])
        self.assertIn("api key required", out["error"])

    def test_send_heartbeats_is_a_flagged_post(self):
        ep = wakatime.SERVICE["endpoints"]["send_heartbeats"]
        self.assertTrue(ep["write"])
        self.assertEqual(ep["method"], "POST")

    def test_summaries_builds_query_string(self):
        out = engine.build_request(wakatime.SERVICE, "summaries",
                                   params={"start": "2026-12-01",
                                           "end": "2026-12-10"},
                                   token="k")
        self.assertIn("start=2026-12-01", out["request"]["url"])
        self.assertIn("end=2026-12-10", out["request"]["url"])


class WakaStatsTests(unittest.TestCase):
    """waka-readme (#22) ka offline hissa — network zero."""

    def test_stats_payload_is_ranked(self):
        from brain import repo14_022_waka_readme as waka_readme
        payload = {"data": {"total_seconds": 3600, "languages": [
            {"name": "Python", "total_seconds": 2700},
            {"name": "YAML", "total_seconds": 900},
        ]}}
        got = waka_readme.TOOLS["waka_readme_stats"]["func"](payload=payload)
        self.assertTrue(got["ok"], got)
        self.assertEqual(got["source"], "stats")
        self.assertEqual(got["rows"][0]["name"], "Python")
        self.assertEqual(got["rows"][0]["percent"], 75.0)
        self.assertEqual(got["rows"][1]["percent"], 25.0)
        self.assertEqual(got["grand_total_human"], "1h 00m")

    def test_summaries_payload_is_aggregated(self):
        from brain import waka_stats
        payload = [
            {"grand_total": {"total_seconds": 600},
             "languages": [{"name": "Go", "total_seconds": 600}]},
            {"grand_total": {"total_seconds": 400},
             "languages": [{"name": "Go", "total_seconds": 300},
                           {"name": "Rust", "total_seconds": 100}]},
        ]
        got = waka_stats.summarize(payload)
        self.assertTrue(got["ok"])
        self.assertEqual(got["source"], "summaries")
        self.assertEqual(got["grand_total_seconds"], 1000.0)
        names = waka_stats.names_only(got)
        self.assertEqual(names, ["Go", "Rust"])

    def test_empty_payload_is_honest(self):
        from brain import waka_stats
        got = waka_stats.summarize({})
        self.assertFalse(got["ok"])
        md = waka_stats.render_markdown(got)
        self.assertIn("No WakaTime data", md)

    def test_markdown_table_shape(self):
        from brain import repo14_022_waka_readme as waka_readme
        payload = {"data": {"languages": [
            {"name": "Python", "total_seconds": 1800},
            {"name": "Bash", "total_seconds": 1800}]}}
        got = waka_readme.TOOLS["waka_readme_markdown"]["func"](payload=payload,
                                                               title="Empire")
        self.assertTrue(got["ok"], got)
        md = got["markdown"]
        self.assertIn("### Empire", md)
        self.assertIn("| Language | Time | Share |", md)
        self.assertIn("| Python |", md)
        self.assertIn("%", md)

    def test_waka_readme_shares_the_wakatime_spec(self):
        from brain import repo14_022_waka_readme as waka_readme
        from brain import wakatime_api
        self.assertEqual(sorted(waka_readme.SERVICE["endpoints"]),
                         sorted(wakatime_api.endpoints()))
        self.assertEqual(waka_readme.SERVICE["name"], "waka_readme")
        self.assertEqual(waka_readme.SERVICE["license"], "MIT")
        self.assertIn("waka_readme_stats", waka_readme.TOOLS)
        self.assertIn("waka_readme_markdown", waka_readme.TOOLS)


class RegistryWiringTests(unittest.TestCase):
    def test_three_adapters_are_discovered(self):
        names = services.adapter_modules()
        for expected in ("repo14_005_aw_webui", "repo14_006_aw_server",
                         "repo14_007_wakatime"):
            self.assertIn(expected, names)

    def test_each_adapter_registers_four_tools(self):
        tools = services.tools()
        for slug in ("aw_webui", "aw_server", "wakatime"):
            for suffix in ("api_info", "api_plan", "api_request", "api_call"):
                self.assertIn("%s_%s" % (slug, suffix), tools)

    def test_status_lists_all_three(self):
        out = services.status()
        self.assertTrue(out["ok"])
        self.assertGreaterEqual(out["adapters"], 29)
        modules = [r["module"] for r in out["rows"]]
        self.assertIn("repo14_005_aw_webui", modules)
        self.assertIn("repo14_006_aw_server", modules)
        self.assertIn("repo14_007_wakatime", modules)


class ApprovalGateTests(unittest.TestCase):
    def test_no_call_without_approval(self):
        for mod, action in ((webui, "info"), (awserver, "buckets"),
                            (wakatime, "current_user")):
            with self.subTest(action=action):
                with self.assertRaises(PermissionError):
                    mod.call(action)


if __name__ == "__main__":
    unittest.main()
