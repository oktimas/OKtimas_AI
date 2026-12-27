"""AutoGen-style group chat layer tests."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import agent_os, groupchat_layer as gc


class GroupChatTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.gc_file = Path(self.tmp.name) / "gc_state.json"
        self.os_file = Path(self.tmp.name) / "os_state.json"
        for mod, attr, val in (
            (gc, "STATE_FILE", str(self.gc_file)),
            (agent_os, "STATE_FILE", str(self.os_file)),
        ):
            p = patch.object(mod, attr, val)
            p.start()
            self.addCleanup(p.stop)

    def test_create_join_list_show(self):
        self.assertIn("GROUP CHAT", gc.gc_create("strategy"))
        agent_os.hire("Ali", "coder")
        self.assertIn("seat", gc.gc_join("GC-1", "Ali"))
        self.assertIn("Ali", gc.gc_show("GC-1"))
        self.assertIn("GC-1", gc.gc_list())

    def test_seat_limit(self):
        gc.gc_create("full")
        for i in range(gc._MAX_SEATS + 1):
            agent_os.hire(f"agent{i}", "generic")
        results = [gc.gc_join("GC-1", f"agent{i}") for i in range(gc._MAX_SEATS + 1)]
        self.assertIn("full", results[-1])

    def test_join_requires_member_agent(self):
        gc.gc_create("war-room")
        self.assertIn("❌", gc.gc_join("GC-1", "nobody"))

    def test_run_round_robin(self):
        gc.gc_create("round-robin")
        agent_os.hire("A1", "coder")
        agent_os.hire("A2", "writer")
        gc.gc_join("GC-1", "A1")
        gc.gc_join("GC-1", "A2")
        with patch.object(gc, "_agent_reply",
                          lambda chat, aid, msg: f"reply-from-{aid}"):
            r = gc.gc_run("GC-1", rounds=2)
        self.assertIn("reply-from-A-1", r)
        self.assertIn("reply-from-A-2", r)

    def test_say_and_dispatcher(self):
        gc.gc_create("sales")
        agent_os.hire("Zed", "analyst")
        gc.gc_join("GC-1", "Zed")
        with patch.object(gc, "_agent_reply",
                          lambda chat, aid, msg: "analysis done"):
            r = gc.gc_say("GC-1", "Zed", "what next?")
        self.assertIn("analysis done", r)
        self.assertIsNone(gc.handle_chat_command("aos hire y"))
        self.assertIn("gc commands", gc.handle_chat_command("gc bogus"))


if __name__ == "__main__":
    unittest.main()
