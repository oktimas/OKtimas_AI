import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
import tempfile
import threading
import unittest
from contextvars import ContextVar
from unittest.mock import patch

from brain.conversation_memory import ConversationMemory


class DashboardConversationSessionTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.memory = ConversationMemory.__new__(ConversationMemory)
        self.memory.DASHBOARD_SESSIONS_FILE = os.path.join(
            self.temp_dir.name, "dashboard_sessions.json"
        )
        self.memory.sessions = {}
        self.memory.history = []
        self.memory.topics = {}
        self.memory.summaries = {}
        self.memory._session_id = ContextVar("test_dashboard_session", default=None)
        self.memory._session_lock = threading.RLock()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_sessions_persist_and_keep_conversation_context_isolated(self):
        first = self.memory.create_dashboard_session()
        second = self.memory.create_dashboard_session()

        with self.memory.dashboard_session(first["id"]):
            self.memory.add("user", "first chat remembers coding project")
            self.memory.add("oktimas", "first chat response")
            first_context = self.memory.get_context("coding project")
        with self.memory.dashboard_session(second["id"]):
            self.memory.add("user", "second chat talks about gardening")
            second_context = self.memory.get_context("gardening")

        self.assertIn("first chat", first_context)
        self.assertNotIn("gardening", first_context)
        self.assertIn("gardening", second_context)
        self.assertNotIn("coding project", second_context)
        self.assertEqual(self.memory.history, [])

        reloaded = ConversationMemory.__new__(ConversationMemory)
        reloaded.DASHBOARD_SESSIONS_FILE = self.memory.DASHBOARD_SESSIONS_FILE
        reloaded.sessions = reloaded._load_dashboard_sessions()
        reloaded.history = []
        reloaded.topics = {}
        reloaded.summaries = {}
        reloaded._session_id = ContextVar("reloaded_dashboard_session", default=None)
        reloaded._session_lock = threading.RLock()
        self.assertEqual(len(reloaded.list_dashboard_sessions()), 2)
        self.assertEqual(reloaded.get_dashboard_session(first["id"])["messages"][0]["message"],
                         "first chat remembers coding project")

    def test_unknown_session_cannot_become_active(self):
        with self.assertRaisesRegex(KeyError, "not found"):
            with self.memory.dashboard_session("missing-session"):
                self.fail("unknown session should not execute")

    def test_failed_session_save_is_reported_without_claiming_saved_data(self):
        with patch.object(
            self.memory, "_save_dashboard_sessions", side_effect=OSError("disk full")
        ):
            with self.assertRaisesRegex(OSError, "disk full"):
                self.memory.create_dashboard_session()
        self.assertEqual(self.memory.sessions, {})

        session = self.memory.create_dashboard_session()
        with patch.object(
            self.memory, "_save_dashboard_sessions", side_effect=OSError("disk full")
        ):
            with self.memory.dashboard_session(session["id"]):
                with self.assertRaisesRegex(OSError, "disk full"):
                    self.memory.add("user", "must not appear as saved")
        self.assertEqual(self.memory.get_dashboard_session(session["id"])["messages"], [])

    def test_corrupt_session_store_raises_instead_of_overwriting(self):
        with open(self.memory.DASHBOARD_SESSIONS_FILE, "w", encoding="utf-8") as store:
            store.write("not json")
        with self.assertRaises(ValueError):
            self.memory._load_dashboard_sessions()


if __name__ == "__main__":
    unittest.main()
