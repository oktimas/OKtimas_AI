"""LangGraph-style flow layer tests."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import flow_layer as fl


class FlowLayerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(fl, "STATE_FILE",
                         str(Path(self.tmp.name) / "flow_state.json"))
        p.start()
        self.addCleanup(p.stop)

    def test_create_node_edge_run_passthrough(self):
        self.assertIn("WORKFLOW", fl.flow_create("research"))
        self.assertIn("NODE", fl.flow_node("FL-1", "gather"))
        self.assertIn("NODE", fl.flow_node("FL-1", "summarize"))
        self.assertIn("EDGE", fl.flow_edge("FL-1", "gather", "summarize"))
        self.assertIn("END", fl.flow_edge("FL-1", "summarize", "END"))
        r = fl.flow_run("FL-1", "quarterly report")
        self.assertIn("RUN", r)
        self.assertIn("pass-through", r)
        self.assertIn("2 nodes", r)

    def test_cycle_detection(self):
        fl.flow_create("cyc")
        fl.flow_node("FL-1", "a")
        fl.flow_node("FL-1", "b")
        fl.flow_edge("FL-1", "a", "b")
        fl.flow_edge("FL-1", "b", "a")
        self.assertIn("Cycle", fl.flow_run("FL-1"))

    def test_node_validation(self):
        fl.flow_create("validator")
        self.assertIn("alnum", fl.flow_node("FL-1", "bad node!"))
        self.assertIn("NODE", fl.flow_node("FL-1", "dup"))
        self.assertIn("pehle se", fl.flow_node("FL-1", "dup"))

    def test_edge_requires_existing_nodes(self):
        fl.flow_create("e")
        self.assertIn("❌", fl.flow_edge("FL-1", "ghost", "END"))

    def test_agent_nodes_invoke_llm(self):
        fl.flow_create("ai")
        fl.flow_node("FL-1", "draft", "writer")
        fl.flow_edge("FL-1", "draft", "END")

        class FakeLLM:
            @staticmethod
            def ask(prompt):
                return "DRAFT OUTPUT"

        with patch("brain.universal_llm.universal_llm",
                   create=True, new=FakeLLM):
            r = fl.flow_run("FL-1", "topic")
        self.assertIn("DRAFT OUTPUT", r)

    def test_dispatcher(self):
        self.assertIsNone(fl.handle_flow_command("aos hire z"))
        self.assertIn("WORKFLOW", fl.handle_flow_command("flow create demo"))
        self.assertIn("flow commands", fl.handle_flow_command("flow bogus"))


if __name__ == "__main__":
    unittest.main()
