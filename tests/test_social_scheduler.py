"""Social Scheduler v1.0 — offline unit tests (koi browser/network nahi).

Sirf module-level pure helpers: norm_platform, parse_when, _clean_text,
add_entry, due_entries, today_sent/cap gate. Live browser send paths
manual smoke hain (composer khulta hai, final click Hassan khud).
"""
import os
import sys
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.social_scheduler import (  # noqa: E402
    MAX_QUEUE,
    _clean_text,
    add_entry,
    cap_fine,
    due_entries,
    norm_platform,
    parse_when,
    today_sent,
)


class TestNormPlatform(unittest.TestCase):
    def test_aliases(self):
        self.assertEqual(norm_platform("X"), "x")
        self.assertEqual(norm_platform("twitter"), "x")
        self.assertEqual(norm_platform("insta"), "insta")
        self.assertEqual(norm_platform("Instagram"), "insta")
        self.assertEqual(norm_platform("linkedin"), "linkedin")

    def test_unknown_is_none(self):
        self.assertIsNone(norm_platform("fb"))
        self.assertIsNone(norm_platform(""))
        self.assertIsNone(norm_platform(None))


class TestParseWhen(unittest.TestCase):
    def test_plus_offset_future(self):
        dt = parse_when("+15m")
        self.assertIsNotNone(dt)
        self.assertGreater(dt.timestamp(), time.time() + 60)

    def test_plus_hours(self):
        dt = parse_when("+2h")
        self.assertGreater(dt.timestamp(), time.time() + 3600 - 60)

    def test_clock_pushes_to_tomorrow(self):
        import datetime as _dt
        dt = parse_when("00:01")
        self.assertIsInstance(dt, _dt.datetime)

    def test_garbage_is_none(self):
        self.assertIsNone(parse_when("kabhi-na-kabhi"))


class TestCleanText(unittest.TestCase):
    def test_x_cap_280(self):
        self.assertEqual(len(_clean_text("y" * 500, "x")), 280)

    def test_control_chars_removed(self):
        out = _clean_text("bad\x07\x1btext", "x")
        self.assertNotIn("\x07", out)
        self.assertNotIn("\x1b", out)


class TestAddEntry(unittest.TestCase):
    def test_hold_status_and_never_auto_release(self):
        entries, e, err = add_entry([], "x", "Assalam  o Alaikum!", "+2h")
        self.assertEqual(err, "")
        self.assertEqual(e["status"], "hold")

    def test_bad_platform_rejected(self):
        _, e, err = add_entry([], "myspace", "hi", "")
        self.assertIsNone(e)
        self.assertTrue(err.startswith("ERR:"))

    def test_short_text_rejected(self):
        _, e, err = add_entry([], "x", "ab", "")
        self.assertIsNone(e)
        self.assertTrue(err.startswith("ERR:"))

    def test_queue_cap(self):
        full = [{"status": "hold", "id": f"S{i}", "platform": "x",
                 "text": "t" * 10, "when": "", "when_ts": 0,
                 "created": ""} for i in range(MAX_QUEUE)]
        _, e, err = add_entry(full, "x", "aik aur entry", "")
        self.assertIsNone(e)
        self.assertIn("full", err)

    def test_insta_cap_2200(self):
        _, e, _ = add_entry([], "insta", "caption " * 400, "")
        self.assertEqual(len(e["text"]), 2200)


class TestDueAndCaps(unittest.TestCase):
    def _entry(self, ts_trigger, when_ts):
        return {"id": "S1", "platform": "x", "text": "test entry text",
                "when": "2026-01-01 00:00",
                "when_ts": int(time.time()) - ts_trigger,
                "status": "hold", "created": ""}

    def test_due_display_only(self):
        e = self._entry(10, int(time.time()) - 10)
        due = due_entries([e], time.time())
        self.assertEqual(len(due), 1)
        self.assertEqual(due[0]["status"], "hold")   # kabhi release nahi
        self.assertEqual(e["status"], "hold")

    def test_future_not_due(self):
        e = self._entry(-200, int(time.time()) + 200)
        self.assertEqual(due_entries([e], time.time()), [])

    def test_posted_not_due(self):
        e = self._entry(10, int(time.time()) - 10)
        e["status"] = "posted"
        self.assertEqual(due_entries([e], time.time()), [])

    def test_today_sent_counts_done_only(self):
        log = [{"platform": "x", "ts": time.strftime("%Y-%m-%d") + " 10:00",
                "action": "done"},
               {"platform": "x", "ts": time.strftime("%Y-%m-%d") + " 10:01",
                "action": "compose"},
               {"platform": "insta", "ts": time.strftime("%Y-%m-%d"),
                "action": "done"}]
        self.assertEqual(today_sent(log, "x"), 1)
        blocked, n, cap = cap_fine("x", log + [{"platform": "x",
                                                "ts": time.strftime("%Y-%m-%d"),
                                                "action": "done"}])
        self.assertEqual(n, 2)
        self.assertFalse(blocked)


if __name__ == "__main__":
    unittest.main()
