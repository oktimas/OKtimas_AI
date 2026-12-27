"""Email Watch v1.0 — offline unit tests (koi IMAP/network nahi).

Pure core: diff_uids, keyword_match, should_sweep + state roundtrip
(STATE_FILE temp par switch karke) + default OFF safety check.
Live IMAP sweep manual smoke hai (OFF default hai — Hassan ke hukam par).
"""
import os
import sys
import tempfile
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools import email_watch as ew  # noqa: E402


class TestDiffUids(unittest.TestCase):
    def test_new_only(self):
        self.assertEqual(ew.diff_uids(["1", "2"], ["2", "3", "4"]),
                         ["3", "4"])

    def test_order_preserved(self):
        self.assertEqual(ew.diff_uids([], ["9", "3", "9"]), ["9", "3"])

    def test_none_safe(self):
        self.assertEqual(ew.diff_uids(None, None), [])

    def test_no_duplicates_in_flush(self):
        # seen bamboo list mein dupes ho to bhi wipe out hona hai
        self.assertEqual(ew.diff_uids(["1", "1"], ["1"]), [])


class TestKeywordMatch(unittest.TestCase):
    def test_match_subject(self):
        self.assertTrue(ew.keyword_match(
            {"subject": "Apna INVOICE #12", "from": "x@y"}, ["invoice"]))

    def test_match_from(self):
        self.assertTrue(ew.keyword_match(
            {"subject": "hi", "from": "Boss @GroqCloud"}, ["groq"]))

    def test_no_match(self):
        self.assertFalse(ew.keyword_match(
            {"subject": "salam", "from": "a@b"}, ["otp"]))

    def test_empty_keywords_pass_all(self):
        self.assertTrue(ew.keyword_match({"subject": "salam"}, []))


class TestShouldSweep(unittest.TestCase):
    def test_off_never_sweeps(self):
        self.assertFalse(ew.should_sweep({"on": False, "last": 0}, 999.0))

    def test_gap_respected(self):
        self.assertFalse(ew.should_sweep(
            {"on": True, "last": 999.0}, 999.0 + ew.POLL_GAP - 5))
        self.assertTrue(ew.should_sweep(
            {"on": True, "last": 999.0}, 999.0 + ew.POLL_GAP + 5))


class TestStateRoundtrip(unittest.TestCase):
    def test_save_load_and_seen_cap(self):
        fd, tmp = tempfile.mkstemp(suffix=".json")
        os.close(fd)
        old, ew.STATE_FILE = ew.STATE_FILE, tmp
        try:
            st = {"on": True, "keywords": ["k1", "k2"], "seen": ["x"] * 400,
                  "last": 5.0, "fails": 1}
            ew._save_state(st)
            st2 = ew._load_state()
            self.assertTrue(st2["on"])
            self.assertEqual(st2["keywords"], ["k1", "k2"])
            self.assertLessEqual(len(st2["seen"]), ew.MAX_SEEN)
            self.assertEqual(st2["fails"], 1)
        finally:
            ew.STATE_FILE = old
            os.unlink(tmp)

    def test_default_off(self):
        fd, tmp = tempfile.mkstemp(suffix=".json")
        os.close(fd)
        # file empty/missing → default state
        os.path.exists(tmp) and os.unlink(tmp)
        old, ew.STATE_FILE = ew.STATE_FILE, tmp
        try:
            st = ew._load_state()
            self.assertFalse(st.get("on", False))
        finally:
            ew.STATE_FILE = old
            os.path.exists(tmp) and os.unlink(tmp)


if __name__ == "__main__":
    unittest.main()
