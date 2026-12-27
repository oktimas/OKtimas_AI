# File: tests/test_live_screen.py
"""Tests for 24/7 live screen daemon (no screenshots — continuous viewing)."""
import os
import sys
import time
import unittest
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault("OKTIMAS_NO_AUTO_LIVE", "1")
from brain import live_screen as ls


class LiveScreenTests(unittest.TestCase):
    def setUp(self):
        ls.stop()
        with ls._LOCK:
            ls._STATE["frame"] = None
        time.sleep(0.1)

    def test_status_initial(self):
        s = ls.status()
        self.assertTrue(s["ok"])
        self.assertFalse(s["running"])

    def test_start_and_status(self):
        with patch("brain.live_screen._grab") as g:
            fake = MagicMock()
            fake.size = (100, 50)
            fake.tobytes.return_value = b"x" * 100
            fake.save = MagicMock()
            g.return_value = fake
            r = ls.start(fps=5, started_by="test")
            self.assertTrue(r["ok"])
            time.sleep(0.5)
            s = ls.status()
            self.assertTrue(s["running"])
            self.assertEqual(s["fps"], 5)
            self.assertEqual(s["started_by"], "test")
            ls.stop()

    def test_start_idempotent(self):
        with patch("brain.live_screen._grab") as g:
            fake = MagicMock()
            fake.size = (100, 50)
            fake.tobytes.return_value = b"x" * 100
            fake.save = MagicMock()
            g.return_value = fake
            r1 = ls.start(fps=2)
            r2 = ls.start(fps=2)
            self.assertTrue(r1["ok"])
            self.assertTrue(r2["ok"])
            self.assertEqual(r2.get("status"), "already_running")
            ls.stop()

    def test_frame_none_before_start(self):
        self.assertIsNone(ls.frame())
        self.assertIsNone(ls.latest_png_path())

    def test_ensure_started(self):
        with patch("brain.live_screen._grab") as g:
            fake = MagicMock()
            fake.size = (100, 50)
            fake.tobytes.return_value = b"x" * 100
            fake.save = MagicMock()
            g.return_value = fake
            r = ls.ensure_started()
            self.assertTrue(r["ok"])
            ls.stop()


if __name__ == "__main__":
    unittest.main()
