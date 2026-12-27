"""LangChain Memory Agent tests — MIT native port (repo #7).

Offline, temp-dir state. Covers upsert (create/dedupe/update), user-scoped
retrieval, the ReAct graph nodes/loop, tool bridge and command dispatcher.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import memory_agent_layer as ma


class MemoryAgentTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.state = str(Path(self.tmp.name) / "state.json")
        self.audit = str(Path(self.tmp.name) / "audit.jsonl")
        p = patch.dict(os.environ, {
            "OKTIMAS_MEMORY_AGENT_STATE": self.state,
            "OKTIMAS_MEMORY_AGENT_AUDIT": self.audit,
            "OKTIMAS_COGNEE_STATE": str(Path(self.tmp.name) / "cog.json"),
            "OKTIMAS_LANGMEM_STATE": str(Path(self.tmp.name) / "lm.json"),
        })
        p.start()
        self.addCleanup(p.stop)

    # -- basics ---------------------------------------------------------
    def test_check_and_stats(self):
        self.assertIn("MEMORY AGENT", ma.check_view())
        g = ma.graph_stats()
        self.assertEqual(g["memories"], 0)
        self.assertEqual(g["license"], "MIT")
        self.assertIn("langchain-ai/memory-agent", g["source"])

    def test_context_parity(self):
        with patch.dict(os.environ, {"USER_ID": "envuser", "MODEL": "m/x"}):
            ctx = ma.Context()
        self.assertEqual(ctx.user_id, "envuser")
        self.assertEqual(ctx.model, "m/x")
        self.assertIn("{user_info}", ctx.system_prompt)

    def test_state_dataclass(self):
        st = ma.State()
        self.assertEqual(st.messages, [])
        st.messages.append({"role": "user", "content": "hi"})
        self.assertEqual(len(st.messages), 1)

    # -- upsert semantics ------------------------------------------------
    def test_upsert_create(self):
        r = ma.upsert_memory("Hassan prefers Roman Urdu", "from chat", "hassan")
        self.assertTrue(r["ok"])
        self.assertEqual(r["op"], "create")
        self.assertEqual(r["namespace"], "memories/hassan")
        self.assertEqual(len(r["id"]), 32)
        m = ma.get_memory(r["id"])
        self.assertEqual(m["content"], "Hassan prefers Roman Urdu")
        self.assertEqual(m["context"], "from chat")

    def test_upsert_dedupe_updates(self):
        a = ma.upsert_memory("Hassan prefers Roman Urdu", "old", "hassan")
        b = ma.upsert_memory("Hassan prefers Roman Urdu", "new", "hassan")
        self.assertEqual(a["id"], b["id"])
        self.assertEqual(b["op"], "dedupe-update")
        self.assertEqual(ma.graph_stats()["memories"], 1)
        self.assertEqual(ma.get_memory(b["id"])["context"], "new")

    def test_upsert_explicit_update(self):
        a = ma.upsert_memory("Old fact about deadline", "c1", "ali")
        b = ma.upsert_memory("Corrected deadline is Friday", "c2", "ali",
                             memory_id=a["id"])
        self.assertTrue(b["ok"])
        self.assertEqual(b["op"], "update")
        self.assertEqual(ma.get_memory(a["id"])["content"],
                         "Corrected deadline is Friday")

    def test_cross_user_update_rejected(self):
        a = ma.upsert_memory("Private note about project", "c", "ali")
        b = ma.upsert_memory("Hacked update", "c", "hassan", memory_id=a["id"])
        self.assertFalse(b["ok"])
        self.assertIn("another user", b["error"])

    def test_upsert_validation(self):
        self.assertFalse(ma.upsert_memory("x")["ok"])
        self.assertFalse(ma.upsert_memory("a" * 50001)["ok"])

    # -- retrieval -------------------------------------------------------
    def test_user_scope_isolation(self):
        ma.upsert_memory("Ali likes tea", "c", "ali")
        ma.upsert_memory("Hassan likes coffee", "c", "hassan")
        self.assertEqual(len(ma.list_memories("ali")), 1)
        self.assertTrue(ma.search_memories("tea", "ali"))
        self.assertFalse(ma.search_memories("tea", "hassan"))
        self.assertEqual(ma.graph_stats()["users"], {"ali": 1, "hassan": 1})

    def test_search_and_context(self):
        ma.upsert_memory("Hassan prefers Roman Urdu replies", "chat", "hassan")
        rows = ma.search_memories("Roman Urdu", "hassan")
        self.assertTrue(rows)
        self.assertIn("similarity", rows[0])
        block = ma.memory_context("Roman Urdu", "hassan")
        self.assertIn("<memories>", block)
        self.assertIn("Hassan prefers Roman Urdu", block)

    def test_format_memories_shape(self):
        out = ma.format_memories([{"id": "abc", "content": "fact",
                                   "context": "ctx", "similarity": 0.5}])
        self.assertIn("[abc]: fact", out)
        self.assertIn("similarity: 0.5", out)
        self.assertIn("context: ctx", out)
        self.assertEqual(ma.format_memories([]), "")

    def test_forget_dry_run_confirm(self):
        mid = ma.upsert_memory("Temporary note", "c", "ali")["id"]
        dry = ma.forget_memory(mid)
        self.assertTrue(dry["dry_run"])
        self.assertEqual(ma.graph_stats()["memories"], 1)
        done = ma.forget_memory(mid, "yes")
        self.assertTrue(done["ok"])
        self.assertEqual(ma.graph_stats()["memories"], 0)
        self.assertFalse(ma.forget_memory("nope")["ok"])

    # -- graph nodes / loop ---------------------------------------------
    def test_call_model_emits_tool_call_on_cue(self):
        st = ma.State([{"role": "user", "content": "Remember that I prefer dark mode."}])
        out = ma.call_model(st, ma.Context(user_id="ali"))
        msg = out["messages"][0]
        self.assertTrue(msg["tool_calls"])
        self.assertEqual(msg["tool_calls"][0]["name"], "upsert_memory")
        self.assertIn("prefer dark mode", msg["tool_calls"][0]["args"]["content"])

    def test_call_model_no_cue_no_tool(self):
        st = ma.State([{"role": "user", "content": "What is the weather?"}])
        out = ma.call_model(st, ma.Context(user_id="ali"))
        self.assertNotIn("tool_calls", out["messages"][0])

    def test_route_message(self):
        self.assertEqual(ma.route_message(ma.State()), ma.END)
        self.assertEqual(ma.route_message(ma.State([
            {"role": "assistant", "content": "x"}])), ma.END)
        self.assertEqual(ma.route_message(ma.State([
            {"role": "assistant", "content": "", "tool_calls": [{"id": "1"}]}])),
            "store_memory")

    def test_store_memory_executes_calls(self):
        st = ma.State([{"role": "assistant", "content": "",
                        "tool_calls": [{"id": "t1", "args": {
                            "content": "Explicit tool fact", "context": "ctx"}}]}])
        out = ma.store_memory(st, ma.Context(user_id="ali"))
        self.assertEqual(out["messages"][0]["role"], "tool")
        self.assertIn("Stored memory", out["messages"][0]["content"])
        self.assertTrue(ma.search_memories("Explicit tool fact", "ali"))

    def test_run_graph_end_to_end(self):
        st = ma.run_graph([{"role": "user", "content": "My name is Hassan."}],
                          ma.Context(user_id="hassan"))
        roles = [m["role"] for m in st.messages]
        self.assertEqual(roles, ["user", "assistant", "tool", "assistant"])
        self.assertTrue(ma.search_memories("Hassan", "hassan"))

    def test_run_graph_custom_responder(self):
        def responder(state, ctx, prompt, tools):
            return {"tool_calls": [{"id": "x", "args": {
                "content": "Injected responder fact", "context": "custom"}}]}
        st = ma.run_graph([{"role": "user", "content": "hi"}],
                          ma.Context(user_id="bob"), responder=responder)
        self.assertTrue(any(m.get("role") == "tool" for m in st.messages))
        self.assertTrue(ma.search_memories("Injected responder fact", "bob"))

    def test_describe_graph(self):
        g = ma.describe_graph()
        self.assertEqual(g["nodes"], ["call_model", "store_memory"])
        self.assertEqual(g["tools"][0]["name"], "upsert_memory")
        self.assertEqual(len(g["edges"]), 4)

    # -- bridges --------------------------------------------------------
    def test_tool_bridge_ops(self):
        self.assertIn("MEMORY AGENT", ma.tool_memory_agent("check"))
        self.assertIn('"ok": true', ma.tool_memory_agent("save", text="Bridge fact"))
        self.assertIn("Bridge fact", ma.tool_memory_agent("search", query="Bridge"))
        self.assertIn("<memories>", ma.tool_memory_agent("context", query="Bridge"))
        self.assertIn("chat", ma.tool_memory_agent("chat", text="hello"))
        self.assertIn("nodes", ma.tool_memory_agent("graph"))
        self.assertTrue(ma.tool_memory_agent("bogus").startswith("❌"))

    def test_tool_bridge_never_raises(self):
        for op in ("check", "stats", "users", "list", "get", "save", "search",
                   "context", "chat", "graph", "forget", "audit"):
            with self.subTest(op=op):
                out = ma.tool_memory_agent(op, memory_id="missing", query="x")
                self.assertIsInstance(out, str)
                self.assertTrue(out)

    def test_command_dispatch(self):
        self.assertIsNone(ma.handle_memory_agent_command("mem add hi"))
        self.assertIn("MEMORY AGENT", ma.handle_memory_agent_command("memoryagent"))
        self.assertIn('"ok": true', ma.handle_memory_agent_command(
            "memoryagent save CLI fact --user hassan"))
        self.assertIn("CLI fact", ma.handle_memory_agent_command(
            "memoryagent search CLI hassan"))

    def test_audit_written(self):
        ma.upsert_memory("Audited fact", "c", "ali")
        rows = ma.audit_tail()
        self.assertTrue(rows)
        self.assertIn("memory_agent", rows[-1])


if __name__ == "__main__":
    unittest.main()
