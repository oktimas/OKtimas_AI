"""Redis Agent Memory Server tests — Apache-2.0 native port (repo #12).

Offline, temp-dir state. Two tiers (session/long-term), background extraction,
metadata-filtered search, owner-scoped recall, bridges.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import agent_memory_layer as a


class AgentMemoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.state = str(Path(self.tmp.name) / "state.json")
        self.audit = str(Path(self.tmp.name) / "audit.jsonl")
        p = patch.dict(os.environ, {
            "OKTIMAS_AGENT_MEMORY_STATE": self.state,
            "OKTIMAS_AGENT_MEMORY_AUDIT": self.audit,
            "OKTIMAS_SUPERMEMORY_STATE": str(Path(self.tmp.name) / "sm.json"),
            "OKTIMAS_COGNEE_STATE": str(Path(self.tmp.name) / "cog.json"),
            "OKTIMAS_LANGMEM_STATE": str(Path(self.tmp.name) / "lm.json"),
        })
        p.start()
        self.addCleanup(p.stop)
        self.srv = a.AgentMemoryServer()

    def test_check_and_stats(self):
        self.assertIn("AGENT MEMORY", a.check_view())
        g = self.srv.stats()
        self.assertEqual(g["sessions"], 0)
        self.assertEqual(g["license"], "Apache-2.0")
        self.assertIn("redis/agent-memory-server", g["source"])

    def test_session_conversation(self):
        c = self.srv.conversation("hassan", "travel")
        r1 = c.user("I am visiting Tokyo next month.")
        r2 = c.assistant("Noted.")
        self.assertTrue(r1["ok"] and r2["ok"])
        self.assertEqual(len(c.messages()), 2)
        self.assertEqual(self.srv.stats()["session_messages"], 2)
        self.assertEqual(self.srv.stats()["queued"], 1)
        self.assertFalse(c.user("x")["ok"])

    def test_owner_session_isolation(self):
        self.srv.conversation("hassan", "travel").user("I like东京")
        self.srv.conversation("ali", "travel").user("I like Paris")
        keys = [s["owner"] for s in self.srv.sessions()]
        self.assertEqual(set(keys), {"hassan", "ali"})
        self.assertEqual(len(self.srv.sessions("ali")), 1)

    def test_session_key_slug(self):
        self.assertEqual(a.AgentMemoryServer.session_key("Hassan Ali", "My Session"),
                         "hassan_ali/my_session")

    def test_background_extraction(self):
        c = self.srv.conversation("hassan", "food")
        c.user("I am vegetarian and prefer spicy food.")
        self.assertEqual(self.srv.stats()["long_term"], 0)
        r = self.srv.drain()
        self.assertEqual(r["done"], 1)
        self.assertGreaterEqual(self.srv.stats()["long_term"], 1)
        self.assertEqual(self.srv.stats()["queued"], 0)
        rows = self.srv.search_long_term_memory("spicy food", "hassan")
        self.assertTrue(rows)

    def test_extract_idempotent(self):
        c = self.srv.conversation("hassan", "food")
        c.user("I prefer dark mode always")
        self.srv.drain()
        n = self.srv.stats()["long_term"]
        self.srv.extract()
        self.assertEqual(self.srv.stats()["long_term"], n)

    def test_extract_new_messages_only(self):
        c = self.srv.conversation("hassan", "food")
        c.user("I prefer dark mode always")
        self.srv.drain()
        n = self.srv.stats()["long_term"]
        c.user("My name is Hassan")
        self.srv.drain()
        self.assertGreater(self.srv.stats()["long_term"], n)

    def test_manual_long_term_memory(self):
        r = self.srv.create_long_term_memory([
            {"text": "User prefers morning meetings", "user_id": "ali",
             "memory_type": "preference"},
            {"text": "Deadline Friday", "user_id": "ali", "memory_type": "event"},
        ])
        self.assertEqual(r["created"], 2)
        st = a._load()["long_term"]
        self.assertEqual(st[r["ids"][0]]["memory_type"], "preference")
        self.assertEqual(st[r["ids"][1]]["memory_type"], "event")

    def test_search_with_type_filter(self):
        self.srv.create_long_term_memory([
            {"text": "User prefers morning meetings", "user_id": "ali",
             "memory_type": "preference"},
            {"text": "Deadline Friday", "user_id": "ali", "memory_type": "event"},
        ])
        self.assertTrue(self.srv.search_long_term_memory("meetings", "ali",
                                                          memory_type="preference"))
        self.assertFalse(self.srv.search_long_term_memory("meetings", "ali",
                                                           memory_type="event"))

    def test_search_owner_isolation(self):
        self.srv.create_long_term_memory([
            {"text": "Hassan prefers tea", "user_id": "hassan"}])
        self.assertTrue(self.srv.search_long_term_memory("tea", "hassan"))
        self.assertFalse(self.srv.search_long_term_memory("tea", "ali"))

    def test_recall_result(self):
        self.srv.create_long_term_memory([
            {"text": "Hassan prefers Roman Urdu", "user_id": "hassan"}])
        r = self.srv.recall("Roman Urdu", "hassan")
        self.assertTrue(r)
        self.assertEqual(len(r), 1)
        self.assertIn("AGENT MEMORY", r.as_prompt())
        self.assertIn("Roman Urdu", r.as_prompt())
        self.assertFalse(bool(a.RecallResult([], "x")))

    def test_metadata_filter(self):
        self.srv.create_long_term_memory([
            {"text": "Meeting note about deployment", "user_id": "ali",
             "metadata": {"team": "ops"}}])
        self.assertTrue(self.srv.search_long_term_memory(
            "deployment", "ali", metadata={"team": "ops"}))
        self.assertFalse(self.srv.search_long_term_memory(
            "deployment", "ali", metadata={"team": "dev"}))

    def test_update(self):
        mid = self.srv.create_long_term_memory([
            {"text": "Old deadline", "user_id": "ali"}])["ids"][0]
        self.assertTrue(self.srv.update(mid, "I prefer Friday deadlines")["ok"])
        st = a._load()["long_term"][mid]
        self.assertIn("Friday", st["text"])
        self.assertEqual(st["memory_type"], "preference")
        self.assertFalse(self.srv.update("nope", "x")["ok"])

    def test_delete_dry_run_confirm(self):
        mid = self.srv.create_long_term_memory([
            {"text": "Temporary memory", "user_id": "ali"}])["ids"][0]
        dry = self.srv.delete(mid)
        self.assertTrue(dry["dry_run"])
        done = self.srv.delete(mid, "yes")
        self.assertTrue(done["ok"])
        self.assertEqual(self.srv.stats()["long_term"], 0)
        self.assertFalse(self.srv.delete("nope")["ok"])

    def test_clear_session(self):
        self.srv.conversation("ali", "s1").user("I like tea")
        r = self.srv.clear_session("ali", "s1")
        self.assertTrue(r["ok"])
        self.assertEqual(r["cleared"], 1)
        self.assertEqual(self.srv.stats()["sessions"], 0)

    def test_tool_bridge_ops(self):
        self.assertIn("AGENT MEMORY", a.tool_agent_memory("check"))
        self.assertIn('"ok": true', a.tool_agent_memory("say", text="I like tea", owner="hassan"))
        self.assertIn('"role"', a.tool_agent_memory("messages", owner="hassan"))
        self.assertIn("done", a.tool_agent_memory("drain"))
        self.assertIn('"ok": true', a.tool_agent_memory("add", text="I like tea", owner="hassan"))
        self.assertIn("tea", a.tool_agent_memory("search", text="tea", owner="hassan"))
        self.assertIn("AGENT MEMORY", a.tool_agent_memory("recall_prompt", text="tea", owner="hassan"))
        self.assertTrue(a.tool_agent_memory("bogus").startswith("❌"))

    def test_tool_bridge_never_raises(self):
        for op in ("check", "stats", "sessions", "messages", "say",
                   "extract", "drain", "add", "search", "recall_prompt",
                   "update", "forget", "clear_session", "audit"):
            with self.subTest(op=op):
                out = a.tool_agent_memory(op, memory_id="missing", text="x")
                self.assertIsInstance(out, str)
                self.assertTrue(out)

    def test_command_dispatch(self):
        self.assertIsNone(a.handle_agent_memory_command("mem add hi"))
        self.assertIn("AGENT MEMORY", a.handle_agent_memory_command("agentmem"))
        self.assertIn('"ok": true', a.handle_agent_memory_command(
            "agentmem say hassan s1 I like tea"))
        self.assertIn("done", a.handle_agent_memory_command("agentmem drain"))
        self.assertIn("AGENT MEMORY", a.handle_agent_memory_command(
            "agentmem recall tea hassan"))

    def test_audit_written(self):
        self.srv.conversation("ali", "s1").user("I like tea")
        rows = a.audit_tail()
        self.assertTrue(rows)
        self.assertIn("agent_memory", rows[-1])


if __name__ == "__main__":
    unittest.main()
