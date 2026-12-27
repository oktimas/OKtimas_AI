"""Offline tests — time-tracking batch (Taskwarrior #12, Timewarrior #13, ActivityWatch #4/#5/#6)."""
from __future__ import annotations

import json
import unittest

from brain import activitywatch_integration as aw
from brain import taskwarrior_integration as tw
from brain import timewarrior_integration as timew

TASK_EXPORT = json.dumps([
    {"id": 1, "uuid": "a1", "description": "Write report", "status": "pending",
     "project": "oktimas", "tags": ["work"], "priority": "H",
     "due": "20240110T000000Z", "entry": "20240101T090000Z", "urgency": 12.5},
    {"id": 2, "uuid": "a2", "description": "Buy milk", "status": "pending",
     "project": "home", "tags": [], "due": "20240105T000000Z", "urgency": 4.0},
    {"id": 3, "uuid": "a3", "description": "Old chore", "status": "completed",
     "project": "home", "end": "20240102T100000Z", "urgency": 0},
])

TIMEW_EXPORT = json.dumps([
    {"start": "20240110T090000Z", "end": "20240110T103000Z", "tags": ["oktimas"]},
    {"start": "20240110T110000Z", "end": "20240110T120000Z", "tags": ["oktimas", "review"]},
    {"start": "20240110T130000Z", "end": "20240110T131500Z", "tags": ["admin"]},
])

AW_EXPORT = json.dumps([
    {"id": "aw-watcher-window_host", "type": "currentwindow", "client": "aw-watcher-window",
     "hostname": "pc", "events": [
         {"timestamp": "2024-01-10T09:00:00Z", "duration": 600,
          "data": {"app": "Code", "title": "main.py"}},
         {"timestamp": "2024-01-10T09:10:00Z", "duration": 300,
          "data": {"app": "Chrome", "title": "docs"}},
         {"timestamp": "2024-01-10T09:15:00Z", "duration": 100,
          "data": {"app": "Code", "title": "test.py"}},
     ]},
    {"id": "aw-watcher-afk_host", "type": "afkstatus", "client": "aw-watcher-afk",
     "hostname": "pc", "events": [
         {"timestamp": "2024-01-10T09:00:00Z", "duration": 800,
          "data": {"status": "not-afk"}},
         {"timestamp": "2024-01-10T09:13:20Z", "duration": 200,
          "data": {"status": "afk"}},
     ]},
])


class TaskwarriorTests(unittest.TestCase):
    def test_parse_and_filter(self) -> None:
        parsed = tw.parse_export(TASK_EXPORT)
        self.assertTrue(parsed["ok"])
        self.assertEqual(parsed["count"], 3)
        pending = tw.filter_tasks(parsed["tasks"], status="pending")
        self.assertEqual(pending["count"], 2)
        home = tw.filter_tasks(parsed["tasks"], project="home")
        self.assertEqual(home["count"], 2)
        tagged = tw.filter_tasks(parsed["tasks"], tag="work")
        self.assertEqual(tagged["count"], 1)

    def test_due_filter_and_bad_input(self) -> None:
        parsed = tw.parse_export(TASK_EXPORT)
        due = tw.filter_tasks(parsed["tasks"], due_before="2024-01-06")
        self.assertEqual(due["count"], 1)
        self.assertFalse(tw.parse_export("not json")["ok"])
        self.assertFalse(tw.parse_export(42)["ok"])

    def test_stats(self) -> None:
        parsed = tw.parse_export(TASK_EXPORT)
        out = tw.stats(parsed["tasks"], now="2024-01-08")
        self.assertEqual(out["pending"], 2)
        self.assertEqual(out["overdue"], 1)  # due 2024-01-05
        self.assertEqual(out["next_due"], "2024-01-05")
        self.assertEqual(out["by_status"]["completed"], 1)


class TimewarriorTests(unittest.TestCase):
    def test_parse_durations(self) -> None:
        parsed = timew.parse_intervals(TIMEW_EXPORT)
        self.assertTrue(parsed["ok"])
        self.assertEqual(parsed["count"], 3)
        self.assertEqual(parsed["total_seconds"], 5400 + 3600 + 900)
        self.assertEqual(parsed["intervals"][0]["duration_seconds"], 5400)

    def test_totals(self) -> None:
        parsed = timew.parse_intervals(TIMEW_EXPORT)
        out = timew.totals_by_tag(parsed["intervals"])
        totals = {row["tag"]: row["seconds"] for row in out["totals"]}
        self.assertEqual(totals["oktimas"], 9000)
        self.assertEqual(totals["admin"], 900)
        self.assertEqual(totals["review"], 3600)

    def test_gaps(self) -> None:
        parsed = timew.parse_intervals(TIMEW_EXPORT)
        out = timew.gaps(parsed["intervals"], min_gap_seconds=600)
        self.assertEqual(out["count"], 2)  # 10:30->11:00 and 12:00->13:00
        self.assertEqual(out["total_gap_seconds"], 1800 + 3600)

    def test_bad_input(self) -> None:
        self.assertFalse(timew.parse_intervals("nope")["ok"])
        empty = timew.parse_intervals([{"start": "bad"}])
        self.assertTrue(empty["ok"])
        self.assertEqual(empty["count"], 0)
        self.assertEqual(empty["skipped"], 1)


class ActivityWatchTests(unittest.TestCase):
    def test_parse(self) -> None:
        parsed = aw.parse_buckets(AW_EXPORT)
        self.assertTrue(parsed["ok"])
        self.assertEqual(parsed["bucket_count"], 2)
        self.assertEqual(parsed["event_count"], 5)

    def test_top_apps(self) -> None:
        out = aw.top_apps(AW_EXPORT)
        apps = {row["app"]: row["seconds"] for row in out["apps"]}
        self.assertEqual(apps["Code"], 700)
        self.assertEqual(apps["Chrome"], 300)
        self.assertEqual(out["apps"][0]["app"], "Code")

    def test_top_titles_and_afk(self) -> None:
        titles = aw.top_titles(AW_EXPORT)
        self.assertEqual(titles["titles"][0]["title"], "main.py")
        split = aw.afk_split(AW_EXPORT)
        self.assertEqual(split["active_seconds"], 800)
        self.assertEqual(split["afk_seconds"], 200)
        self.assertAlmostEqual(split["active_ratio"], 0.8, places=3)

    def test_bad_input(self) -> None:
        self.assertFalse(aw.parse_buckets("nope")["ok"])
        self.assertFalse(aw.parse_buckets(42)["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertEqual(tw.info()["license"], "MIT")
        self.assertEqual(timew.info()["license"], "MIT")
        self.assertIn("MPL", aw.info()["license"])
        self.assertEqual(aw.info()["numbers"], [4, 5, 6])


if __name__ == "__main__":
    unittest.main()
