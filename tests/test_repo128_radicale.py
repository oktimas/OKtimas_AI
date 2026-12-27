"""Real loopback-only Radicale CalDAV test; no external service or account."""
from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from brain import repo128_radicale as repo128


ICAL = """BEGIN:VCALENDAR\r
VERSION:2.0\r
PRODID:-//OKTIMAS//Repo128//EN\r
BEGIN:VEVENT\r
UID:oktimas-repo128@example.invalid\r
DTSTAMP:20261205T120000Z\r
DTSTART:20261206T120000Z\r
DTEND:20261206T130000Z\r
SUMMARY:OKTIMAS local CalDAV test\r
END:VEVENT\r
END:VCALENDAR\r
"""


class Repo128RadicaleTests(unittest.TestCase):
    def test_metadata_gplv3_and_local_only(self) -> None:
        info = repo128.info()
        self.assertEqual(info["number"], 128)
        self.assertEqual(info["package_version"], "3.9.3")
        self.assertEqual(info["license"], "GPL-3.0-or-later")
        self.assertTrue(info["package_available"])
        self.assertEqual(info["bind"], "127.0.0.1 only")
        self.assertTrue((repo128.ROOT / "COPYING.radicale").is_file())

    def test_real_local_radicale_caldav_and_stop(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            storage = Path(td) / "storage"
            with repo128.start_radicale(storage, timeout_seconds=30) as service:
                self.assertTrue(service.status()["running"])
                self.assertTrue(service.base_url.startswith("http://127.0.0.1:"))
                propfind = repo128.request_radicale(service.service_id, "PROPFIND", "/", body='<?xml version="1.0"?><propfind xmlns="DAV:"><prop><resourcetype/></prop></propfind>', depth="0")
                self.assertTrue(propfind["ok"], propfind)
                self.assertIn("multistatus", propfind["body"])
                made = repo128.request_radicale(service.service_id, "MKCALENDAR", "/calendar", body="")
                self.assertTrue(made["ok"], made)
                put = repo128.request_radicale(service.service_id, "PUT", "/calendar/event.ics", body=ICAL, content_type="text/calendar; charset=utf-8", if_none_match="*")
                self.assertTrue(put["ok"], put)
                got = repo128.request_radicale(service.service_id, "GET", "/calendar/event.ics")
                self.assertTrue(got["ok"], got)
                self.assertIn("OKTIMAS local CalDAV test", got["body"])
                removed = repo128.request_radicale(service.service_id, "DELETE", "/calendar/event.ics")
                self.assertTrue(removed["ok"], removed)
                bad = repo128.tool_request(service_id=service.service_id, method="GET", path="https://example.com/")
                self.assertFalse(bad["ok"])
                service_id = service.service_id
            self.assertFalse(repo128.service_status(service_id)["ok"])
            self.assertFalse(service.process.poll() is None)
            self.assertTrue(storage.exists())

    def test_unknown_service_and_unknown_method(self) -> None:
        result = repo128.tool_request(service_id="nope", method="GET", path="/")
        self.assertFalse(result["ok"])
        result = repo128.tool_request(service_id="nope", method="CONNECT", path="/")
        self.assertFalse(result["ok"])


if __name__ == "__main__":
    unittest.main()
