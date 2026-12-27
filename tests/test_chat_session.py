# -*- coding: utf-8 -*-
"""Chat Session tests — offline, temp file, injection-safe."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tempfile

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")

from tools import chat_session as cs  # noqa: E402


class ChatSessionTests(unittest.TestCase):
    def setUp(self):
        fd, self.path = tempfile.mkstemp(prefix="chat_", suffix=".json")
        os.close(fd)
        os.remove(self.path)
        self._old = cs.CHAT_FILE
        cs.CHAT_FILE = self.path

    def tearDown(self):
        cs.CHAT_FILE = self._old
        try:
            if os.path.exists(self.path):
                os.remove(self.path)
        except OSError:
            pass

    def test_add_turn_creates_session(self):
        r = cs.add_turn("", "user", "salam dost")
        self.assertTrue(r["ok"])
        sess = cs.get_session(r["session_id"])
        self.assertIsNotNone(sess)
        self.assertEqual(len(sess["turns"]), 1)
        self.assertEqual(sess["turns"][0]["role"], "user")

    def test_title_from_first_user_text(self):
        r = cs.add_turn("", "user", "oktimas ko mera task yaad rakho please")
        sess = cs.get_session(r["session_id"])
        self.assertIn("oktimas", sess["title"].lower())

    def test_add_turn_reuses_session(self):
        r1 = cs.add_turn("", "user", "pehla")
        cs.add_turn(r1["session_id"], "assistant", "jawab")
        r2 = cs.add_turn(r1["session_id"], "user", "doosra")
        sess = cs.get_session(r1["session_id"])
        self.assertEqual(r2["session_id"], r1["session_id"])
        self.assertEqual(len(sess["turns"]), 3)

    def test_bad_role_rejected(self):
        self.assertFalse(cs.add_turn("", "hacker", "x")["ok"])

    def test_empty_text_rejected(self):
        self.assertFalse(cs.add_turn("", "user", "   ")["ok"])

    def test_text_length_capped(self):
        long_text = "A" * 99999
        r = cs.add_turn("", "user", long_text)
        sess = cs.get_session(r["session_id"])
        self.assertEqual(len(sess["turns"][0]["text"]), cs.MAX_TEXT)

    def test_bad_id_rejected(self):
        self.assertIsNone(cs.get_session("../../etc/passwd"))
        self.assertFalse(cs.add_turn("../../evil", "user", "x")["ok"])
        self.assertFalse(cs.delete_session("not-hex-at-all")["ok"])

    def test_delete_session(self):
        r = cs.add_turn("", "user", "temp")
        self.assertTrue(cs.delete_session(r["session_id"])["ok"])
        self.assertIsNone(cs.get_session(r["session_id"]))
        self.assertFalse(cs.delete_session(r["session_id"])["ok"])

    def test_clear_needs_confirm(self):
        cs.add_turn("", "user", "kuch")
        self.assertFalse(cs.clear_sessions()["ok"])
        r = cs.clear_sessions("confirm")
        self.assertTrue(r["ok"])
        self.assertEqual(r["cleared"], 1)
        self.assertEqual(cs.list_sessions(), [])

    def test_rename(self):
        r = cs.add_turn("", "user", "x")
        rr = cs.rename_session(r["session_id"], "Empire Planning")
        self.assertTrue(rr["ok"])
        self.assertEqual(cs.get_session(r["session_id"])["title"],
                         "Empire Planning")

    def test_command_routing(self):
        cs.add_turn("", "user", "routed")
        out = cs.chat_session_command("chat list")
        self.assertIn("routed", out)
        self.assertIsNone(cs.chat_session_command("task add | x"))
        self.assertIsNone(cs.chat_session_command(None))
        self.assertIn("help", cs.chat_session_command("chat").lower())

    def test_command_delete_flow(self):
        r = cs.add_turn("", "user", "del me")
        sid = r["session_id"]
        self.assertIn("delete", cs.chat_session_command(
            "chat delete %s" % sid).lower())
        self.assertIsNone(cs.get_session(sid))

    def test_never_raises(self):
        for bad in (None, 123, "chat delete ../..", "chat clear",
                    "chat show !!!!", object()):
            try:
                out = cs.tool_chat_session(bad)
            except Exception as e:              # noqa: BLE001
                self.fail("tool raised: %r" % e)
            # non-chat input -> None (house pattern, "not my command")
            self.assertTrue(out is None or isinstance(out, str))
        # chat input hamesha str
        self.assertIsInstance(cs.tool_chat_session("chat help"), str)

    def test_corrupt_file_recovered(self):
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write("{corrupt json!!!")
        self.assertEqual(cs.list_sessions(), [])
        r = cs.add_turn("", "user", "recovered")
        self.assertTrue(r["ok"])


if __name__ == "__main__":
    unittest.main()
