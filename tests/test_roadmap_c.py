"""Fast offline tests for roadmap/memory_consolidation.py and benchmarks_stage2.py."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

from roadmap.benchmarks_stage2 import (
    append_trend,
    ci_check,
    compare,
    read_trend,
    render_html,
    render_pdf,
)
from roadmap.memory_consolidation import consolidate, health_report, render_report

NOW = datetime(2026, 11, 29, 12, 0, tzinfo=timezone.utc)


def _record(text: str, confidence: float, days_ago: int = 0, **extra):
    created = NOW - timedelta(days=days_ago)
    return {"text": text, "confidence": confidence, "created_at": created.isoformat(), **extra}


class MemoryConsolidationTests(unittest.TestCase):
    def test_weekly_grouping_keep_limit_and_no_input_mutation(self):
        records = [
            _record(f"old-{i}", 0.1 + i / 100, days_ago=21) for i in range(7)
        ] + [_record(f"new-{i}", 0.9 - i / 100, days_ago=1) for i in range(7)]
        snapshot = json.dumps(records, sort_keys=True)

        result = consolidate(records, now=NOW, weekly=True, keep_per_week=5)

        self.assertTrue(result["ok"])
        self.assertEqual(len(result["weeks"]), 2)
        self.assertEqual(len(result["kept"]), 10)
        self.assertEqual(len(result["dropped"]), 4)
        self.assertTrue(all(row["kept"] == 5 for row in result["weeks"]))
        self.assertTrue(all(set(row["week"]).issubset("0123456789-W") for row in result["weeks"]))
        self.assertEqual(json.dumps(records, sort_keys=True), snapshot)
        self.assertFalse(result["policy"]["mutated_input"])

    def test_recency_boost_ranks_recent_record_first(self):
        # Same ISO week, equal confidence: only the recency boost separates them.
        older = _record("older", 0.9, days_ago=1)
        newer = _record("newer", 0.9, days_ago=0)
        result = consolidate([older, newer], now=NOW, weekly=True, keep_per_week=1)
        self.assertEqual([item["text"] for item in result["kept"]], ["newer"])
        self.assertEqual([item["text"] for item in result["dropped"]], ["older"])

    def test_decay_applies_only_to_older_weeks(self):
        newest = _record("new", 1.0, days_ago=1)
        older = _record("old", 1.0, days_ago=8)
        result = consolidate([newest, older], now=NOW, keep_per_week=5)
        by_text = {item["text"]: item for item in result["kept"]}
        self.assertAlmostEqual(by_text["new"]["confidence"], 1.0)
        self.assertAlmostEqual(by_text["old"]["confidence"], 0.9)
        self.assertAlmostEqual(by_text["old"]["original_confidence"], 1.0)
        self.assertAlmostEqual(result["weeks"][0]["decay_factor"], 0.9)

    def test_health_report_counts_stale_duplicates_and_empty(self):
        records = [
            _record("same", 1.0, days_ago=0),
            _record("same", 1.0, days_ago=0),
            _record("stale", 0.5, days_ago=45),
            {"text": "   ", "confidence": 0.9, "created_at": NOW.isoformat()},
        ]
        report = health_report(records, now=NOW)
        self.assertEqual(report["total"], 4)
        self.assertEqual(report["stale_count"], 1)
        self.assertEqual(report["duplicate_count"], 1)
        self.assertEqual(report["empty_count"], 1)
        self.assertGreaterEqual(report["score"], 0.0)
        self.assertLessEqual(report["score"], 1.0)
        self.assertFalse(report["eligible"])

    def test_health_report_healthy_data_is_eligible(self):
        records = [_record(f"unique-{i}", 0.95, days_ago=1) for i in range(3)]
        report = health_report(records, now=NOW)
        self.assertEqual(report["duplicate_count"], 0)
        self.assertEqual(report["stale_count"], 0)
        self.assertTrue(report["eligible"])
        self.assertAlmostEqual(report["avg_confidence"], 0.95)

    def test_render_report_escapes_html(self):
        html = render_report({"<script>": "<img src=x onerror=alert(1)>", "n": 3})
        self.assertIn("&lt;script&gt;", html)
        self.assertIn("&lt;img", html)
        self.assertNotIn("<img", html)
        self.assertNotIn("<script>", html)


class BenchmarkStage2Tests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = os.path.join(tmp.name, "nested", "trend.jsonl")

    @staticmethod
    def _entry(score: float, ts: str = "2026-11-29T00:00:00Z", suite: str = "core"):
        return {"ts": ts, "suite": suite, "score": score}

    def test_append_trend_creates_file_and_enforces_bound(self):
        result = append_trend(self.path, self._entry(1.0), max_rows=3)
        self.assertTrue(result["ok"])
        self.assertTrue(os.path.isfile(self.path))
        for value in (0.2, 0.3, 0.4, 0.5):
            self.assertTrue(append_trend(self.path, self._entry(value), max_rows=3)["ok"])
        rows = read_trend(self.path, limit=100)
        self.assertEqual(len(rows), 3)
        self.assertEqual([row["score"] for row in rows], [0.3, 0.4, 0.5])
        self.assertEqual(result["count"], 1)

    def test_append_trend_rejects_invalid_entry_without_writing(self):
        result = append_trend(self.path, {"ts": "x", "score": 1.0})
        self.assertFalse(result["ok"])
        self.assertIn("suite", result["error"])
        self.assertFalse(os.path.exists(self.path))

    def test_read_trend_order_and_limit(self):
        for index in range(5):
            append_trend(self.path, self._entry(index / 10, ts=f"2026-11-29T00:0{index}:00Z"))
        self.assertEqual([row["score"] for row in read_trend(self.path)], [0.0, 0.1, 0.2, 0.3, 0.4])
        self.assertEqual([row["score"] for row in read_trend(self.path, limit=2)], [0.3, 0.4])
        self.assertEqual(read_trend(os.path.join(os.path.dirname(self.path), "missing.jsonl")), [])

    def test_compare_regression_stable_and_improved(self):
        baseline = {"categories": {"coding": 0.8, "research": 0.7}, "score": 0.75}
        stable = compare(baseline, {"categories": {"coding": 0.79, "research": 0.72}, "score": 0.755})
        self.assertEqual(stable["verdict"], "stable")
        improved = compare(baseline, {"categories": {"coding": 0.9, "research": 0.8}, "score": 0.85})
        self.assertEqual(improved["verdict"], "improved")
        worse = compare(baseline, {"categories": {"coding": 0.6, "research": 0.7}, "score": 0.65})
        self.assertEqual(worse["verdict"], "regression")
        self.assertEqual(worse["regressions"], ["coding"])
        self.assertAlmostEqual(worse["deltas"]["coding"], -0.2)
        self.assertTrue(worse["eligible"])

    def test_ci_check_raises_alert_on_regression(self):
        runs = [
            {"score": 0.8, "categories": {"coding": 0.8}},
            {"score": 0.9, "categories": {"coding": 0.9}},
            {"score": 0.84, "categories": {"coding": 0.84}},
        ]
        result = ci_check(runs)
        self.assertEqual(result["verdict"], "regression")
        self.assertTrue(result["eligible"])
        kinds = {alert["kind"] for alert in result["alerts"]}
        self.assertIn("regression_vs_previous", kinds)
        self.assertIn("regression_vs_best", kinds)

    def test_ci_check_improvement_and_insufficient_runs(self):
        rising = [
            {"score": 0.5, "categories": {"coding": 0.5}},
            {"score": 0.6, "categories": {"coding": 0.6}},
        ]
        self.assertEqual(ci_check(rising)["verdict"], "improved")
        short = ci_check([{"score": 0.5, "categories": {"coding": 0.5}}])
        self.assertFalse(short["eligible"])
        self.assertEqual(short["alerts"], ["insufficient_runs"])

    def test_render_html_escapes_values(self):
        html = render_html({"<b>": "<svg onload=alert(1)>", "ok": True})
        self.assertIn("&lt;b&gt;", html)
        self.assertIn("&lt;svg", html)
        self.assertNotIn("<svg", html)

    def test_render_pdf_is_valid_minimal_document(self):
        data = render_pdf({"verdict": "stable", "deltas": {"coding": 0.01}, "note": "(x)\\y"})
        self.assertTrue(data.startswith(b"%PDF-"))
        self.assertTrue(data.rstrip().endswith(b"%%EOF"))
        self.assertIn(b"xref\n0 6\n", data)
        self.assertIn(b"trailer", data)
        self.assertIn(b"/Root 1 0 R", data)
        self.assertIn(b"\\(x\\)\\\\y", data)
        xref_pos = data.index(b"xref\n")
        declared = int(data.split(b"startxref\n", 1)[1].splitlines()[0])
        self.assertEqual(declared, xref_pos)


if __name__ == "__main__":
    unittest.main()
