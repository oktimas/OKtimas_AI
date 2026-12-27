# -*- coding: utf-8 -*-
"""Chat window UI-logic tests — headless (Tk render nahi): brain-reply
fallback, history render data path, deletion flow."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault("OKTIMAS_CHAT_FILE",
                      tempfile.mktemp(prefix="chatwin_", suffix=".json"))

import chat_window as cw  # noqa: E402
from tools import chat_session as cs  # noqa: E402


class BrainReplyTests(unittest.TestCase):
    def test_brain_reply_never_raises(self):
        # process() heavy/might fail — wrapper kabhi raise nahi karta
        try:
            out = cw._brain_reply("chat list")
        except Exception as e:                  # noqa: BLE001
            self.fail("brain_reply raised: %r" % e)
        self.assertTrue(out is None or isinstance(out, str))

    def test_brain_reply_none_safe(self):
        # nonsense import-safe path: even if master_brain import fails,
        # wrapper returns str ya None (honest error)
        out = cw._brain_reply("")
        self.assertTrue(out is None or isinstance(out, str))


class HistoryDataPathTests(unittest.TestCase):
    def setUp(self):
        fd, self.path = tempfile.mkstemp(prefix="chatsess_", suffix=".json")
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

    def test_add_and_render_flow(self):
        r = cs.add_turn("", "user", "salam")
        sid = r["session_id"]
        cs.add_turn(sid, "assistant", "salam Hassan!")
        sess = cs.get_session(sid)
        self.assertEqual(len(sess["turns"]), 2)
        self.assertEqual(sess["turns"][1]["role"], "assistant")

    def test_delete_flow_then_fresh(self):
        r = cs.add_turn("", "user", "temp")
        sid = r["session_id"]
        self.assertTrue(cs.delete_session(sid)["ok"])
        # renderer ke liye: koi session nahi -> get_session None
        self.assertIsNone(cs.get_session(sid))
        r2 = cs.add_turn("", "user", "naya")
        self.assertTrue(r2["ok"])

    def test_max_turns_bound_constant(self):
        self.assertLess(cw.MAX_TURNS_SHOWN, 500)
        self.assertLess(cw.MAX_BUBBLE, 10000)


if __name__ == "__main__":
    unittest.main()
