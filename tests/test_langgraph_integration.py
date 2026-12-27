"""LangGraph integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import langgraph_integration as lg


class LangGraphIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_is_langgraph_available(self):
        self.assertIsInstance(lg.is_langgraph_available(), bool)

    def test_langgraph_get_info(self):
        info = lg.langgraph_get_info()
        self.assertEqual(info["name"], "LangGraph")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("langchain-ai/langgraph", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))
        # New capabilities should be listed
        self.assertIn("langgraph_create_react_agent", info["capabilities"])
        self.assertIn("langgraph_tool_node", info["capabilities"])
        self.assertIn("langgraph_interrupt_approval", info["capabilities"])
        self.assertIn("langgraph_sqlite_checkpointer", info["capabilities"])
        self.assertIn("langgraph_register_capability", info["capabilities"])

    def test_langgraph_memory_add_and_search(self):
        res = lg.langgraph_memory_add("LangGraph test entry " + str(time.time()),
                                      namespace="lgtest")
        self.assertIn("MEMORY", res)
        rows = lg.langgraph_memory_search("LangGraph", namespace="lgtest", k=2)
        self.assertIsInstance(rows, list)

    def test_langgraph_workflow_run_noop_when_unavailable(self):
        with patch.object(lg, "_LANGGRAPH_AVAILABLE", False):
            out = lg.langgraph_workflow_run(
                state={"x": 1},
                nodes={"n1": lambda s: s},
                edges=[("__start__", "n1")],
            )
        self.assertEqual(out, {"x": 1})

    def test_langgraph_workflow_run_executes_start_edge(self):
        if not lg.is_langgraph_available():
            self.skipTest("LangGraph is not installed")
        out = lg.langgraph_workflow_run(
            state={"x": 1},
            nodes={"increment": lambda state: {"x": state["x"] + 1}},
            edges=[("__start__", "increment"), ("increment", "__end__")],
        )
        self.assertEqual(out, {"x": 2})

    def test_create_state_graph_none_when_unavailable(self):
        with patch.object(lg, "_LANGGRAPH_AVAILABLE", False):
            self.assertIsNone(lg.create_state_graph({}, []))

    def test_add_langgraph_edge_none_when_none(self):
        self.assertIsNone(lg.add_langgraph_edge(None, "a", "b"))

    def test_langgraph_create_react_agent_uses_current_prompt_parameter(self):
        if not lg.is_langgraph_available():
            self.skipTest("LangGraph is not installed")
        created = object()
        calls = []

        def modern_factory(*, model, tools, checkpointer=None, prompt=None):
            calls.append((model, tools, checkpointer, prompt))
            return created

        with patch("langgraph.prebuilt.create_react_agent", new=modern_factory):
            result = lg.langgraph_create_react_agent(
                model="model", tools=[], state_modifier="system prompt"
            )

        self.assertIs(result, created)
        self.assertEqual(calls, [("model", [], None, "system prompt")])

    def test_langgraph_create_react_agent_supports_legacy_parameter(self):
        if not lg.is_langgraph_available():
            self.skipTest("LangGraph is not installed")
        created = object()
        calls = []

        def legacy_factory(*, model, tools, checkpointer=None, state_modifier=None):
            calls.append((model, tools, checkpointer, state_modifier))
            return created

        with patch("langgraph.prebuilt.create_react_agent", new=legacy_factory):
            result = lg.langgraph_create_react_agent(
                model="model", tools=[], state_modifier="system prompt"
            )

        self.assertIs(result, created)
        self.assertEqual(calls, [("model", [], None, "system prompt")])

    def test_langgraph_create_react_agent_returns_none_when_unavailable(self):
        with patch.object(lg, "_LANGGRAPH_AVAILABLE", False):
            self.assertIsNone(lg.langgraph_create_react_agent(model=None, tools=[]))

    def test_langgraph_tool_node_returns_object_when_available(self):
        node = lg.langgraph_tool_node(tools=[])
        if lg.is_langgraph_available():
            self.assertIsNotNone(node)
        else:
            self.assertIsNone(node)

    def test_langgraph_interrupt_approval_returns_dict(self):
        if not lg.is_langgraph_available():
            result = lg.langgraph_interrupt_approval(
                contract_id="ct-1", step="test step", step_number=1,
            )
            self.assertFalse(result["approved"])
            return

        decision = {
            "approved": True,
            "reason": "verified",
            "evidence": "test evidence",
        }
        with patch("langgraph.types.interrupt", return_value=decision):
            result = lg.langgraph_interrupt_approval(
                contract_id="ct-1", step="test step", step_number=1,
            )
        self.assertEqual(result, decision)

    def test_langgraph_sqlite_checkpointer_creates_object(self):
        cp = lg.langgraph_sqlite_checkpointer(
            db_path=os.path.join(self.tmp.name, "checkpoints.sqlite3")
        )
        self.assertIsNotNone(cp)

    def test_langgraph_register_capability(self):
        msg = lg.langgraph_register_capability("test_langgraph_capability")
        self.assertIsInstance(msg, str)
        self.assertIn("test_langgraph_capability", msg)


if __name__ == "__main__":
    unittest.main()
