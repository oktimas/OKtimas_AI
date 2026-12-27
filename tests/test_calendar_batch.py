"""Offline tests — calendar/tasks batch 2 (CalDAV #148/149/150, Vikunja #161, Tasks.org #162)."""
from __future__ import annotations

import unittest

from brain import caldav_integration as cal
from brain import tasks_org_integration as tasks_org
from brain import vikunja_integration as vk

ICS = (
    "BEGIN:VCALENDAR\r\nVERSION:2.0\r\n"
    "BEGIN:VEVENT\r\nUID:e1\r\nDTSTART:20240110T090000Z\r\n"
    "DTEND:20240110T100000Z\r\nSUMMARY:Team sync (with a very long title that\r\n"
    "  continues here)\r\nSTATUS:CONFIRMED\r\nEND:VEVENT\r\n"
    "BEGIN:VEVENT\r\nUID:e2\r\nDTSTART;VALUE=DATE:20240112\r\n"
    "SUMMARY:All-day offsite\r\nLOCATION:Office\r\nEND:VEVENT\r\n"
    "END:VCALENDAR\r\n"
)

VTODO = (
    "BEGIN:VCALENDAR\r\nVERSION:2.0\r\n"
    "BEGIN:VTODO\r\nUID:t1\r\nSUMMARY:Milk\r\nDUE:20240105\r\n"
    "STATUS:NEEDS-ACTION\r\nPRIORITY:5\r\nCATEGORIES:home,errands\r\nEND:VTODO\r\n"
    "BEGIN:VTODO\r\nUID:t2\r\nSUMMARY:Done thing\r\nSTATUS:COMPLETED\r\n"
    "COMPLETED:20240103T120000Z\r\nEND:VTODO\r\n"
    "BEGIN:VTODO\r\nUID:t3\r\nSUMMARY:Report\r\nDUE:20240110\r\nEND:VTODO\r\n"
    "END:VCALENDAR\r\n"
)


class CaldavTests(unittest.TestCase):
    def test_parse_events_and_folding(self) -> None:
        out = cal.parse_ical(ICS)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["count"], 2)
        first = out["events"][0]
        self.assertEqual(first["uid"], "e1")
        self.assertIn("continues here", first["summary"])
        self.assertEqual(first["duration_seconds"], 3600)
        second = out["events"][1]
        self.assertTrue(second["all_day"])
        self.assertEqual(second["start"], "2024-01-12")

    def test_build_and_roundtrip(self) -> None:
        built = cal.build_vevent("Deep work", "20240110T090000Z", "20240110T110000Z")
        self.assertTrue(built["ok"], built)
        self.assertIn("BEGIN:VEVENT", built["ical"])
        parsed = cal.parse_ical(built["ical"])
        self.assertEqual(parsed["count"], 1)
        self.assertEqual(parsed["events"][0]["duration_seconds"], 7200)

    def test_upcoming(self) -> None:
        events = cal.parse_ical(ICS)["events"]
        out = cal.upcoming(events, "2024-01-11", days=1)
        self.assertEqual(out["count"], 1)
        self.assertEqual(out["events"][0]["uid"], "e2")

    def test_url_and_bad_input(self) -> None:
        self.assertEqual(cal.caldav_url("https://dav.example", "hassan", "cal")["url"],
                         "https://dav.example/hassan/cal/")
        self.assertFalse(cal.caldav_url("ftp://x")["ok"])
        self.assertFalse(cal.parse_ical(42)["ok"])
        self.assertFalse(cal.build_vevent("", "20240101T000000Z")["ok"])


class VikunjaTests(unittest.TestCase):
    TASK = {"id": 7, "title": "Ship it", "done": False, "due_date": "2024-02-01T00:00:00Z",
            "priority": 3, "project_id": 2, "labels": [{"title": "work"}], "percent_done": 0.5}

    def test_normalize(self) -> None:
        rec = vk.normalize_task(self.TASK)
        self.assertEqual(rec["title"], "Ship it")
        self.assertEqual(rec["due_date"], "2024-02-01")
        self.assertEqual(rec["labels"], ["work"])

    def test_build_payload(self) -> None:
        out = vk.build_task("New task", due_date="2024-03-01", priority=4,
                            description="details", project_id=2)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["payload"]["due_date"], "2024-03-01T00:00:00Z")
        self.assertEqual(out["payload"]["priority"], 4)
        self.assertIn("/projects/2/tasks", out["endpoint"])
        self.assertFalse(vk.build_task("")["ok"])

    def test_filter(self) -> None:
        tasks = [self.TASK, {"id": 8, "title": "Done", "done": True, "project_id": 2}]
        self.assertEqual(vk.filter_tasks(tasks, done=False)["count"], 1)
        self.assertEqual(vk.filter_tasks(tasks, project_id=2)["count"], 2)
        self.assertEqual(vk.filter_tasks(tasks, due_before="2024-01-15")["count"], 0)

    def test_url(self) -> None:
        self.assertEqual(vk.api_url("https://tasks.example", "/api/v1/tasks")["url"],
                         "https://tasks.example/api/v1/tasks")
        self.assertFalse(vk.api_url("nope")["ok"])


class TasksOrgTests(unittest.TestCase):
    def test_parse_vtodo(self) -> None:
        out = tasks_org.parse_vtodo(VTODO)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["count"], 3)
        milk = out["tasks"][0]
        self.assertEqual(milk["summary"], "Milk")
        self.assertEqual(milk["due"], "2024-01-05")
        self.assertEqual(milk["categories"], ["home", "errands"])

    def test_due_summary(self) -> None:
        tasks = tasks_org.parse_vtodo(VTODO)["tasks"]
        out = tasks_org.due_summary(tasks, "2024-01-08")
        self.assertEqual(out["open"], 2)
        self.assertEqual(out["completed"], 1)
        self.assertEqual(out["overdue"], 1)  # Milk due 2024-01-05
        self.assertEqual(out["next_due"], "2024-01-10")

    def test_bad_input(self) -> None:
        self.assertFalse(tasks_org.parse_vtodo(None)["ok"])
        self.assertFalse(tasks_org.due_summary("nope")["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertIn("GPL-3.0", cal.info()["license"])
        self.assertEqual(vk.info()["license"], "AGPL-3.0")
        self.assertEqual(tasks_org.info()["license"], "GPL-3.0")


if __name__ == "__main__":
    unittest.main()
