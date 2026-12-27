"""WhatsApp Layer v1.0 — offline unit tests (koi browser/network nahi).

Sirf module-level helpers test hain jo browser engine ke bagair chal
sakte hain: sanitize_text, drafts add/rm/trim, outbox cap/keep,
count_today/can_send, _classify_qr. Live WA paths manual smoke hain.
"""
import os
import sys
import tempfile
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.whatsapp_layer import (  # noqa: E402
    OUTBOX_KEEP,
    WA_DAILY_CAP,
    WA_MAX_DRAFTS,
    WA_MAX_LEN,
    _classify_qr,
    add_draft,
    can_send,
    count_today,
    load_drafts,
    load_outbox,
    record_outbox,
    remove_draft,
    sanitize_text,
    save_drafts,
)


class TestSanitizeText(unittest.TestCase):
    def test_strips_trailing_whitespace_and_crlf(self):
        self.assertEqual(sanitize_text("a\r\n b  \r\n"), "a\n b")
        # poore message ke leading/trailing whitespace trim hote hain
        self.assertEqual(sanitize_text("\n\n  hello \n\n"), "hello")

    def test_empty_and_none(self):
        self.assertEqual(sanitize_text(""), "")
        self.assertEqual(sanitize_text(None), "")

    def test_cap_4000(self):
        t = sanitize_text("x" * (WA_MAX_LEN + 500))
        self.assertLessEqual(len(t), WA_MAX_LEN)
        self.assertEqual(len(t), WA_MAX_LEN)


class TestDraftStore(unittest.TestCase):
    def test_roundtrip(self):
        fd, path = tempfile.mkstemp(suffix=".json")
        os.close(fd)
        try:
            drafts, did, entry = add_draft([], "salam dost", 2, "Ali")
            self.assertEqual(len(drafts), 1)
            save_drafts(drafts, path)
            loaded = load_drafts(path)
            self.assertEqual(len(loaded), 1)
            self.assertEqual(loaded[0]["id"], did)
            self.assertEqual(loaded[0]["text"], "salam dost")
            self.assertEqual(loaded[0]["chat_index"], 2)
        finally:
            os.unlink(path)

    def test_draft_ids_unique_same_second(self):
        drafts, did1, _e = add_draft([], "pehla", 1)
        drafts, did2, _e = add_draft(drafts, "dusra", 1)
        self.assertNotEqual(did1, did2)  # same-second ids bhi unique
        self.assertEqual(len(drafts), 2)

    def test_add_trims_to_max(self):
        drafts = []
        for _ in range(WA_MAX_DRAFTS + 5):
            drafts, _did, _e = add_draft(drafts, "t{}".format(_), 1)
        self.assertEqual(len(drafts), WA_MAX_DRAFTS)

    def test_remove_draft(self):
        drafts, did, _e = add_draft([], "text", 1)
        kept, removed = remove_draft(drafts, did)
        self.assertTrue(removed)
        self.assertEqual(kept, [])
        kept, removed = remove_draft(drafts, "nope")
        self.assertFalse(removed)
        self.assertEqual(len(kept), 1)


class TestDailyCap(unittest.TestCase):
    def test_count_today_and_cap(self):
        outbox = [{"ts": "2026-10-27 10:00:00", "text": "a", "chat": "x"}]
        self.assertEqual(count_today(outbox, day="2026-10-27"), 1)
        self.assertEqual(count_today(outbox, day="2026-10-28"), 0)

    def test_can_send_blocks_at_cap(self):
        # NOTE: aaj ki date dynamic use karo — test date-sensitive nahi rahe
        day = time.strftime("%Y-%m-%d")
        outbox = [{"ts": day + " 10:%02d:00" % (i % 60),
                   "text": "a", "chat": "x"}
                  for i in range(WA_DAILY_CAP)]
        allowed, n, cap = can_send(outbox)
        self.assertFalse(allowed)
        self.assertEqual(n, WA_DAILY_CAP)
        self.assertEqual(cap, WA_DAILY_CAP)
        allowed, n, _cap = can_send(outbox[:-1])
        self.assertTrue(allowed)


class TestOutbox(unittest.TestCase):
    def test_record_keeps_last_entries(self):
        fd, path = tempfile.mkstemp(suffix=".json")
        os.close(fd)
        try:
            outbox = []
            n_total = OUTBOX_KEEP + 5
            for i in range(n_total):
                outbox, _n, _allowed = record_outbox(outbox, "m%d" % i,
                                                     "chat", path=path,
                                                     cap=10 ** 6)
            self.assertEqual(len(outbox), OUTBOX_KEEP)
            self.assertEqual(outbox[-1]["text"], "m%d" % (n_total - 1))
            loaded = load_outbox(path)
            self.assertEqual(len(loaded), OUTBOX_KEEP)
        finally:
            os.unlink(path)


class TestQRClassify(unittest.TestCase):
    def test_qr_canvas_detect(self):
        self.assertTrue(_classify_qr({"qr": True, "hints": ""}))

    def test_hint_text_detect(self):
        for hint in ("Scan me", "USE WHATSAPP ON YOUR COMPUTER",
                     "keep me signed in"):
            self.assertTrue(_classify_qr({"qr": False, "hints": hint}))

    def test_logged_in_is_not_qr(self):
        self.assertFalse(_classify_qr({"qr": False, "hints": "chats"}))


if __name__ == "__main__":
    unittest.main()
