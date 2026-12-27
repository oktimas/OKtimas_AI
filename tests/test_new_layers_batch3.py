"""Batch3 new layers smoke tests."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class Batch3LayersSmokeTests(unittest.TestCase):
    def test_gpt_researcher(self):
        from brain import gpt_researcher_layer as L
        self.assertEqual(L.gpt_researcher_get_info()["name"], "GPT-Researcher")
        self.assertIn("plan", L.plan("AI agents").lower())
        self.assertIn("Researched", L.research("AI agents"))
        self.assertIn("Report", L.report("AI agents"))
        self.assertIsNone(L.handle_gpt_researcher("foo bar"))
        self.assertIn("GPT-RESEARCHER", L.handle_gpt_researcher("gptr check"))

    def test_n8n(self):
        from brain import n8n_layer as L
        self.assertEqual(L.n8n_get_info()["name"], "n8n")
        self.assertIn("workflow", L.workflow_create("w1"))
        self.assertIn("node", L.node_add("w1", "http"))
        self.assertIn("connected", L.connect("w1", "a", "b"))
        self.assertIn("executed", L.execute("w1").lower())
        self.assertIsNone(L.handle_n8n("foo bar"))
        self.assertIn("N8N", L.handle_n8n("n8n check"))

    def test_dify(self):
        from brain import dify_layer as L
        self.assertEqual(L.dify_get_info()["name"], "Dify")
        self.assertIn("app", L.app_create("a1", "chat"))
        self.assertIn("dataset", L.dataset_create("d1"))
        self.assertIn("prompt set", L.prompt_set("a1", "hi"))
        self.assertIn("not integrated", L.run_app("a1", "hello"))
        self.assertIsNone(L.handle_dify("foo bar"))
        self.assertIn("DIFY", L.handle_dify("dify check"))

    def test_langflow(self):
        from brain import langflow_layer as L
        self.assertEqual(L.langflow_get_info()["name"], "Langflow")
        self.assertIn("flow", L.flow_create("f1"))
        self.assertIn("component", L.component_add("f1", "llm"))
        self.assertIn("connected", L.connect("f1", "a", "b"))
        self.assertIn("Flow", L.run_flow("f1"))
        self.assertIsNone(L.handle_langflow("foo bar"))
        self.assertIn("LANGFLOW", L.handle_langflow("langflow check"))

    def test_arize_phoenix(self):
        from brain import arize_phoenix_layer as L
        self.assertEqual(L.arize_phoenix_get_info()["name"], "Arize Phoenix")
        self.assertIn("trace", L.trace_add("t1"))
        self.assertIn("span", L.span_add("t1", "s1"))
        self.assertIn("eval", L.eval_add("t1", "acc", "0.9"))
        self.assertIsNone(L.handle_arize_phoenix("foo bar"))
        self.assertIn("PHOENIX", L.handle_arize_phoenix("phoenix check"))


if __name__ == "__main__":
    unittest.main()
