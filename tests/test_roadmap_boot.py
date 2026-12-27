"""Offline tests for boot profiling and the audit viewer."""
import json
import tempfile
import unittest
from pathlib import Path

from roadmap import audit_viewer, boot_profile


class BootProfileTests(unittest.TestCase):
    def test_measure_uses_injected_runner_and_records_errors(self):
        def runner(name):
            if name == "broken":
                raise RuntimeError("boom")
            return {"fast": 0.2, "slow": 3.0}[name]
        rows = boot_profile.measure(["fast", "slow", "broken"], runner=runner)
        self.assertEqual(len(rows), 3)
        self.assertIsNone(rows[-1]["seconds"])
        self.assertIn("RuntimeError", rows[-1]["error"])

    def test_budget_report_honest_verdict(self):
        rows = [
            {"module": "a", "seconds": 1.0, "error": None},
            {"module": "b", "seconds": 2.0, "error": None},
        ]
        report = boot_profile.budget_report(rows, target_s=4.0)
        self.assertTrue(report["eligible"])
        self.assertEqual(report["total_seconds"], 3.0)
        self.assertEqual(report["median_module_seconds"], 1.5)
        self.assertFalse(boot_profile.budget_report(
            rows + [{"module": "c", "seconds": None, "error": "x"}], 4.0)["eligible"])

    def test_cache_plan_and_render_escape(self):
        rows = [{"module": "<img>", "seconds": 3.0, "error": None}]
        report = boot_profile.budget_report(rows, target_s=100.0)
        plan = boot_profile.cache_plan(report)
        self.assertTrue(plan["actions"])
        html = boot_profile.render_report(report, plan)
        self.assertIn("&lt;img&gt;", html)
        self.assertNotIn("<img>", html)

    def test_default_runner_real_cold_import(self):
        seconds = boot_profile.default_runner("json")
        self.assertGreaterEqual(seconds, 0.0)
        self.assertLess(seconds, 30.0)


class AuditViewerTests(unittest.TestCase):
    def test_read_entries_masks_secrets_and_skips_bad_lines(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "audit.jsonl"
            path.write_text(
                json.dumps({"ts": "t1", "act": "a", "d": "key sk-abcdefgh12345678"}) + "\n"
                + "not-json\n"
                + json.dumps({"ts": "t2", "act": "b", "d": "ok"}) + "\n",
                encoding="utf-8")
            rows = audit_viewer.read_entries(path)
            self.assertEqual(len(rows), 3)
            self.assertIn("MASKED", rows[0]["d"])
            self.assertNotIn("sk-abcdefgh12345678", rows[0]["d"])

    def test_chain_status_is_honest_for_plain_log(self):
        entries = [{"ts": "t1", "act": "a"}]
        result = audit_viewer.verify_chain(entries)
        self.assertIsNone(result["verified"])
        self.assertIn("not claimed", result["note"])

    def test_chain_detects_tampering(self):
        import hashlib
        body = {"ts": "t1", "act": "a"}
        digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode("utf-8")).hexdigest()
        entries = [dict(body, prev_hash="", hash=digest),
                   dict({"ts": "t2", "act": "b"}, prev_hash="bad", hash="bad")]
        self.assertFalse(audit_viewer.verify_chain(entries)["ok"])

    def test_build_and_render_escape(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "a.jsonl"
            path.write_text(json.dumps({"ts": "t", "act": "<x>", "d": "<script>"}) + "\n",
                            encoding="utf-8")
            report = audit_viewer.build(path)
            html = audit_viewer.render_html(report)
            self.assertIn("&lt;script&gt;", html)
            self.assertNotIn("<script>", html)
            self.assertEqual(report["acts"][0][0], "<x>")


if __name__ == "__main__":
    unittest.main()
