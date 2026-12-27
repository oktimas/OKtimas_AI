# -*- coding: utf-8 -*-
"""Desktop panel ↔ shared chat_session wiring tests — headless (Tk
instantiate nahi hota): module import, chat-store hook, history render
data-path (mocked methods), delete/clear flow shared file par."""
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault("OKTIMAS_CHAT_FILE",
                      tempfile.mktemp(prefix="dtopchat_", suffix=".json"))

from brain import desktop_app as da  # noqa: E402
from tools import chat_session as cs  # noqa: E402


class ModuleImportTests(unittest.TestCase):
    def test_import_safe(self):
        self.assertTrue(hasattr(da, "DesktopApp"))

    def test_chat_store_returns_module(self):
        app = object.__new__(da.DesktopApp)
        cs_mod = da.DesktopApp._chat_store(app)
        self.assertIsNotNone(cs_mod)
        self.assertTrue(hasattr(cs_mod, "add_turn"))
        self.assertTrue(hasattr(cs_mod, "clear_sessions"))

    def test_chat_store_never_raises(self):
        import tools
        with mock.patch.dict(sys.modules, {"tools.chat_session": None}), \
                mock.patch.object(tools, "chat_session", None):
            app = object.__new__(da.DesktopApp)
            self.assertIsNone(da.DesktopApp._chat_store(app))


class SharedHistoryDataPathTests(unittest.TestCase):
    """Render/delete/clear methods ko UI ke bina chalao (headless mock)."""

    def setUp(self):
        fd, self.path = tempfile.mkstemp(prefix="dtophist_", suffix=".json")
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

    def _make_app(self, appended):
        app = object.__new__(da.DesktopApp)
        app.chat_sid = None
        app._append = lambda kind, text: appended.append((kind, text))
        app.lbl_session = mock.Mock()
        app.chat = mock.Mock()
        app.tk = mock.Mock()
        return app

    def test_render_shows_last_session_turns(self):
        r = cs.add_turn("", "user", "salam Hassan")
        sid = r["session_id"]
        cs.add_turn(sid, "assistant", "salam Dost!")
        appended = []
        app = self._make_app(appended)
        da.DesktopApp._render_shared_history(app)
        self.assertEqual(app.chat_sid, sid)
        kinds = {k for k, _ in appended}
        self.assertIn("you", kinds)
        self.assertIn("ok", kinds)
        texts = " ".join(t for _, t in appended)
        self.assertIn("salam Hassan", texts)
        self.assertIn("salam Dost!", texts)

    def test_render_empty_state(self):
        appended = []
        app = self._make_app(appended)
        da.DesktopApp._render_shared_history(app)
        self.assertIsNone(app.chat_sid)
        self.assertIn("nayi chat", app.lbl_session.configure.call_args[1]["text"])

    def test_delete_session_flow(self):
        r = cs.add_turn("", "user", "temp msg")
        sid = r["session_id"]
        appended = []
        app = self._make_app(appended)
        app.chat_sid = sid
        app.tk.messagebox.askyesno.return_value = True
        da.DesktopApp.delete_chat_session(app)
        self.assertIsNone(cs.get_session(sid))
        self.assertIsNone(app.chat_sid)

    def test_delete_cancel_keeps_session(self):
        r = cs.add_turn("", "user", "keep msg")
        sid = r["session_id"]
        app = self._make_app([])
        app.chat_sid = sid
        app.tk.messagebox.askyesno.return_value = False
        da.DesktopApp.delete_chat_session(app)
        self.assertIsNotNone(cs.get_session(sid))
        self.assertEqual(app.chat_sid, sid)

    def test_clear_all_flow(self):
        cs.add_turn("", "user", "ek")
        cs.add_turn("", "user", "do")
        appended = []
        app = self._make_app(appended)
        app.tk.messagebox.askyesno.return_value = True
        da.DesktopApp.clear_chat_history(app)
        self.assertEqual(cs.list_sessions(), [])
        self.assertIsNone(app.chat_sid)

    def test_send_saves_user_turn_shared(self):
        """send() ka shared-save block: add_turn call hoga, sid update hoga."""
        app = self._make_app([])
        app.busy = False
        app.entry = mock.Mock()
        app.entry.get.return_value = "desktop se salam"
        app.lbl_status = mock.Mock()
        captured = {}

        def fake_add_turn(sid, role, text):
            captured["sid"] = sid
            captured["role"] = role
            captured["text"] = text
            return {"ok": True, "session_id": "abcd1234", "turns": 1}

        with mock.patch.object(cs, "add_turn", side_effect=fake_add_turn), \
                mock.patch.object(da, "threading") as th:
            th.Thread = mock.Mock()
            da.DesktopApp.send(app)
        self.assertEqual(captured["role"], "user")
        self.assertEqual(captured["text"], "desktop se salam")
        self.assertEqual(app.chat_sid, "abcd1234")


if __name__ == "__main__":
    unittest.main()
