"""Offline tests — batch 11 (Wazuh #468, Canvas LMS #586)."""
from __future__ import annotations

import unittest

from brain import canvas_integration as canvas
from brain import wazuh_integration as wazuh

ALERTS = [
    {"id": "1", "timestamp": "2024-01-01T10:00:00Z",
     "rule": {"id": "5710", "level": 12, "description": "SSH brute force",
              "groups": ["syslog", "sshd"], "mitre": {"technique": ["T1110"]}},
     "agent": {"name": "web01"}, "data": {"srcip": "1.2.3.4"}},
    {"id": "2", "timestamp": "2024-01-01T10:01:00Z",
     "rule": {"id": "5710", "level": 12, "description": "SSH brute force",
              "mitre": {"technique": ["T1110"]}},
     "agent": {"name": "web01"}},
    {"id": "3", "rule": {"id": "1002", "level": 7, "description": "File changed"},
     "agent": {"name": "db01"}},
]


class WazuhTests(unittest.TestCase):
    def test_normalize(self) -> None:
        rec = wazuh.normalize_alert(ALERTS[0])
        self.assertEqual(rec["rule_id"], "5710")
        self.assertEqual(rec["level"], 12)
        self.assertEqual(rec["agent"], "web01")
        self.assertEqual(rec["srcip"], "1.2.3.4")
        self.assertEqual(rec["mitre"], ["T1110"])
        self.assertFalse(wazuh.tool_alert("bad")["ok"])

    def test_triage(self) -> None:
        out = wazuh.triage(ALERTS)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["total"], 3)
        self.assertEqual(out["critical"], 2)  # level >= 12
        self.assertEqual(out["top_rules"][0]["count"], 2)
        self.assertEqual(out["top_techniques"][0], {"value": "T1110", "count": 2})
        self.assertEqual(out["top_agents"][0], {"value": "web01", "count": 2})
        self.assertFalse(wazuh.triage("nope")["ok"])


class CanvasTests(unittest.TestCase):
    def test_weighted_grade(self) -> None:
        out = canvas.weighted_grade([
            {"name": "Homework", "weight": 40, "score": 80, "possible": 100},
            {"name": "Final", "weight": 60, "score": 90, "possible": 100},
        ])
        self.assertTrue(out["ok"], out)
        self.assertAlmostEqual(out["overall_percent"], 86.0, places=3)
        self.assertEqual(out["graded_weight"], 100)

    def test_weighted_grades_list(self) -> None:
        out = canvas.weighted_grade([
            {"name": "Quiz", "weight": 50,
             "grades": [{"score": 18, "possible": 20}, {"score": 9, "possible": 10}]},
            {"name": "Exam", "weight": 50, "score": 70, "possible": 100},
        ])
        self.assertTrue(out["ok"], out)
        # Quiz total 96.67% (27/28.0? actually 27/30=90%), Exam 70% -> 80%
        self.assertAlmostEqual(out["overall_percent"], 80.0, places=2)

    def test_grade_errors(self) -> None:
        self.assertFalse(canvas.weighted_grade([])["ok"])
        self.assertFalse(canvas.weighted_grade([{"weight": -1}])["ok"])
        self.assertFalse(canvas.weighted_grade([{"weight": 10, "score": 1, "possible": 0}])["ok"])

    def test_assignment_and_url(self) -> None:
        rec = canvas.normalize_assignment({"id": 5, "name": "Essay", "points_possible": 50,
                                           "published": True, "submission_types": ["online_text_entry"]})
        self.assertEqual(rec["points_possible"], 50.0)
        self.assertTrue(rec["published"])
        out = canvas.api_url("https://canvas.example", "/api/v1/courses", {"per_page": 50})
        self.assertIn("/api/v1/courses?per_page=50", out["url"])
        self.assertFalse(canvas.api_url("http://x")["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertIn("NOASSERTION", wazuh.info()["license"])
        self.assertEqual(canvas.info()["license"], "AGPL-3.0")


if __name__ == "__main__":
    unittest.main()
