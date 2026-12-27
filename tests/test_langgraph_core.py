"""LangGraph Core tests — MIT native extension (repo #15).

Gap-check verified: stdlib-only StateGraph core extends the existing optional-
SDK langgraph_integration and domain-specific langgraph_workflow.
"""
import json
import operator
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import langgraph_core as G


class LangGraphCoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.state = str(Path(self.tmp.name) / "state.json")
        self.audit = str(Path(self.tmp.name) / "audit.jsonl")
        p = patch.dict(os.environ, {
            "OKTIMAS_LANGGRAPH_CORE_STATE": self.state,
            "OKTIMAS_LANGGRAPH_CORE_AUDIT": self.audit,
        })
        p.start()
        self.addCleanup(p.stop)

    def test_check_and_stats(self):
        self.assertIn("LANGGRAPH CORE", G.check_view())
        g = G.stats()
        self.assertEqual(g["license"], "MIT")
        self.assertIn("langchain-ai/langgraph", g["source"])

    def test_state_graph_basic(self):
        graph = G.StateGraph()
        graph.add_node("a", lambda s: {"x": 1})
        graph.add_node("b", lambda s: {"y": s["x"] + 1})
        graph.add_edge(G.START, "a")
        graph.add_edge("a", "b")
        graph.add_edge("b", G.END)
        out = graph.compile().invoke({}, {"thread_id": "t1"})
        self.assertEqual(out["x"], 1)
        self.assertEqual(out["y"], 2)

    def test_conditional_edges(self):
        graph = G.StateGraph()
        graph.add_node("route", lambda s: {"n": len(str(s.get("text", "")))})
        graph.add_node("short", lambda s: {"verdict": "short"})
        graph.add_node("long", lambda s: {"verdict": "long"})
        graph.add_edge(G.START, "route")
        graph.add_conditional_edges(
            "route", lambda s: "long" if s["n"] > 5 else "short",
            {"long": "long", "short": "short"})
        graph.add_edge("short", G.END)
        graph.add_edge("long", G.END)
        c = graph.compile()
        self.assertEqual(c.invoke({"text": "hi"}, {"thread_id": "a"})["verdict"], "short")
        self.assertEqual(c.invoke({"text": "long text"}, {"thread_id": "b"})["verdict"], "long")

    def test_reducer_no_double_merge(self):
        graph = G.StateGraph({"items": operator.add})
        graph.add_node("a", lambda s: {"items": [1]})
        graph.add_node("b", lambda s: {"items": [2]})
        graph.add_edge(G.START, "a")
        graph.add_edge("a", "b")
        graph.add_edge("b", G.END)
        out = graph.compile().invoke({"items": []}, {"thread_id": "r"})
        self.assertEqual(out["items"], [1, 2])

    def test_stream_values_and_updates(self):
        c = G.demo_graph()
        rows = list(c.stream({"input": "hi"}, {"thread_id": "sv"}))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["verdict"], "short")
        updates = list(c.stream({"input": "hello world"},
                                {"thread_id": "su"}, mode="updates"))
        self.assertGreaterEqual(len(updates), 2)
        self.assertIn("echo", updates[0])

    def test_checkpointer_thread_isolation(self):
        cp = G.Checkpointer()
        cp.put("alice", {"x": 1}, "a")
        cp.put("bob", {"x": 2}, "a")
        self.assertEqual(cp.get("alice")["state"], {"x": 1})
        self.assertEqual(cp.get("bob")["state"], {"x": 2})
        self.assertEqual(set(cp.list()), {"alice", "bob"})
        self.assertTrue(cp.clear("alice"))
        self.assertFalse(cp.clear("ghost"))

    def test_get_and_update_state(self):
        c = G.demo_graph()
        c.invoke({"input": "hi"}, {"thread_id": "t"})
        snap = c.get_state({"thread_id": "t"})
        self.assertIn("state", snap)
        r = c.update_state({"thread_id": "t"}, {"extra": 9})
        self.assertTrue(r["ok"])
        self.assertEqual(c.get_state({"thread_id": "t"})["state"]["extra"], 9)

    def test_interrupt_and_resume(self):
        c = G.interrupt_graph()
        paused = c.invoke({"input": "x"}, {"thread_id": "i1"})
        self.assertIn(G.INTERRUPT_KEY, paused)
        self.assertEqual(c.get_state({"thread_id": "i1"})["next"], "gate")
        resumed = c.invoke(G.Command(resume=True), {"thread_id": "i1"})
        self.assertTrue(resumed.get("approved"))
        self.assertNotIn(G.INTERRUPT_KEY, resumed)

    def test_interrupt_before(self):
        g = G.StateGraph()
        g.add_node("a", lambda s: {"v": 1})
        g.add_edge(G.START, "a")
        g.add_edge("a", G.END)
        c = g.compile(interrupt_before=["a"])
        out = c.invoke({"x": 0}, {"thread_id": "ib"})
        self.assertIn(G.INTERRUPT_KEY, out)
        self.assertEqual(out[G.INTERRUPT_KEY][0]["node"], "a")

    def test_send_fanout(self):
        g = G.StateGraph({"items": operator.add})
        def fanout(s):
            return [G.Send("collect", {"v": 1}), G.Send("collect", {"v": 2})]
        g.add_node("fan", fanout)
        g.add_node("collect", lambda s: {"items": [s["v"]]})
        g.add_edge(G.START, "fan")
        g.add_edge("fan", G.END)
        out = g.compile().invoke({"items": []}, {"thread_id": "fan"})
        self.assertEqual(out["items"], [1, 2])

    def test_subgraph_as_node(self):
        inner = G.demo_graph()
        outer = G.StateGraph()
        outer.add_node("sub", lambda s: inner.invoke({"input": s.get("input", "")},
                                                      {"thread_id": "inner"}))
        outer.add_edge(G.START, "sub")
        outer.add_edge("sub", G.END)
        out = outer.compile().invoke({"input": "hi"}, {"thread_id": "outer"})
        self.assertEqual(out["verdict"], "short")

    def test_retry_policy(self):
        calls = {"n": 0}
        def flaky(s):
            calls["n"] += 1
            if calls["n"] < 3:
                raise RuntimeError("transient")
            return {"ok": True}
        g = G.StateGraph()
        g.add_node("a", flaky, retry=G.RetryPolicy(max_attempts=3))
        g.add_edge(G.START, "a")
        g.add_edge("a", G.END)
        out = g.compile().invoke({}, {"thread_id": "retry"})
        self.assertTrue(out["ok"])
        self.assertEqual(calls["n"], 3)

    def test_demo_graph(self):
        out = G.demo_graph().invoke({"input": "hello world"}, {"thread_id": "d"})
        self.assertEqual(out["text"], "HELLO WORLD")
        self.assertEqual(out["verdict"], "long")

    def test_tool_bridge_ops(self):
        self.assertIn("LANGGRAPH CORE", G.tool_langgraph_core("check"))
        self.assertIn("verdict", G.tool_langgraph_core("demo", text="hi", thread="tc"))
        self.assertIn("verdict", G.tool_langgraph_core("stream", text="hello world"))
        self.assertIn("paused", G.tool_langgraph_core("interrupt_demo", thread="ti"))
        self.assertIn("demo", G.tool_langgraph_core("graphs"))
        self.assertTrue(G.tool_langgraph_core("bogus").startswith("❌"))

    def test_tool_bridge_never_raises(self):
        for op in ("check", "stats", "graphs", "demo", "stream",
                   "interrupt_demo", "threads", "audit"):
            with self.subTest(op=op):
                out = G.tool_langgraph_core(op, text="x")
                self.assertIsInstance(out, str)
                self.assertTrue(out)

    def test_command_dispatch(self):
        self.assertIsNone(G.handle_langgraph_core_command("lg other"))
        self.assertIn("LANGGRAPH CORE", G.handle_langgraph_core_command("lgcore"))
        self.assertIn("verdict", G.handle_langgraph_core_command("lgcore demo hi c1"))
        self.assertIn("license", G.handle_langgraph_core_command("lgcore stats"))

    def test_audit_written(self):
        G.demo_graph().invoke({"input": "hi"}, {"thread_id": "au"})
        rows = G.audit_path().read_text(encoding="utf-8").splitlines()
        self.assertTrue(rows)
        self.assertIn("langgraph_core", rows[-1])


if __name__ == "__main__":
    unittest.main()
