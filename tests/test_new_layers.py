"""New layers smoke tests (OpenManus, Skyvern, OmniParser, Graphiti, LightRAG, Daytona, STORM, Activepieces)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class NewLayersSmokeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    # OpenManus
    def test_openmanus_info(self):
        from brain import openmanus_layer as L
        info = L.openmanus_get_info()
        self.assertEqual(info["name"], "OpenManus")
        self.assertEqual(info["license"], "MIT")

    def test_openmanus_plan_run(self):
        from brain import openmanus_layer as L
        self.assertIn("Plan", L.plan_goal("build a todo app"))
        self.assertIn("Run", L.run_agent("agent1", "build a todo app"))

    def test_openmanus_dispatcher(self):
        from brain import openmanus_layer as L
        self.assertIsNone(L.handle_openmanus("foo bar"))
        self.assertIn("OPENMANUS", L.handle_openmanus("openmanus check"))

    # Skyvern
    def test_skyvern_info(self):
        from brain import skyvern_layer as L
        info = L.skyvern_get_info()
        self.assertEqual(info["name"], "Skyvern")

    def test_skyvern_task_plan(self):
        from brain import skyvern_layer as L
        self.assertIn("task", L.task_add("t1", "https://example.com", "login"))
        self.assertIn("plan", L.plan_task("t1").lower())

    def test_skyvern_dispatcher(self):
        from brain import skyvern_layer as L
        self.assertIsNone(L.handle_skyvern("foo bar"))
        self.assertIn("SKYVERN", L.handle_skyvern("skyvern check"))

    # OmniParser
    def test_omniparser_info(self):
        from brain import omni_parser_layer as L
        info = L.omni_parser_get_info()
        self.assertEqual(info["name"], "OmniParser")

    def test_omniparser_parse(self):
        from brain import omni_parser_layer as L
        out = L.parse_screen("Submit button\nUsername input\nCancel")
        self.assertIn("elements detected", out)

    def test_omniparser_dispatcher(self):
        from brain import omni_parser_layer as L
        self.assertIsNone(L.handle_omniparser("foo bar"))
        self.assertIn("OMNIPARSER", L.handle_omniparser("omniparser check"))

    # Graphiti
    def test_graphiti_info(self):
        from brain import graphiti_layer as L
        info = L.graphiti_get_info()
        self.assertEqual(info["name"], "Graphiti")

    def test_graphiti_entity_edge(self):
        from brain import graphiti_layer as L
        self.assertIn("entity", L.entity_add("A", "concept"))
        self.assertIn("-->", L.edge_add("A", "rel", "B"))

    def test_graphiti_dispatcher(self):
        from brain import graphiti_layer as L
        self.assertIsNone(L.handle_graphiti("foo bar"))
        self.assertIn("GRAPHITI", L.handle_graphiti("graphiti check"))

    # LightRAG
    def test_lightrag_info(self):
        from brain import lightrag_layer as L
        info = L.lightrag_get_info()
        self.assertEqual(info["name"], "LightRAG")

    def test_lightrag_ingest_query(self):
        from brain import lightrag_layer as L
        self.assertIn("ingested", L.ingest("Python is great. Python is fast."))
        self.assertIn("entities", L.query("local", "python"))

    def test_lightrag_dispatcher(self):
        from brain import lightrag_layer as L
        self.assertIsNone(L.handle_lightrag("foo bar"))
        self.assertIn("LIGHTRAG", L.handle_lightrag("lightrag check"))

    # Daytona
    def test_daytona_info(self):
        from brain import daytona_layer as L
        info = L.daytona_get_info()
        self.assertEqual(info["name"], "Daytona")

    def test_daytona_workspace(self):
        from brain import daytona_layer as L
        self.assertIn("created", L.ws_create("w1"))
        self.assertIn("started", L.ws_start("w1"))
        self.assertIn("completed", L.run_cmd("w1", "echo hi"))

    def test_daytona_dispatcher(self):
        from brain import daytona_layer as L
        self.assertIsNone(L.handle_daytona("foo bar"))
        self.assertIn("DAYTONA", L.handle_daytona("daytona check"))

    # STORM
    def test_storm_info(self):
        from brain import storm_layer as L
        info = L.storm_get_info()
        self.assertEqual(info["name"], "STORM")

    def test_storm_outline_draft(self):
        from brain import storm_layer as L
        self.assertIn("Outline", L.gen_outline("AI agents"))
        self.assertIn("Draft", L.gen_draft("AI agents"))

    def test_storm_dispatcher(self):
        from brain import storm_layer as L
        self.assertIsNone(L.handle_storm("foo bar"))
        self.assertIn("STORM", L.handle_storm("storm check"))

    # Activepieces
    def test_activepieces_info(self):
        from brain import activepieces_layer as L
        info = L.activepieces_get_info()
        self.assertEqual(info["name"], "Activepieces")

    def test_activepieces_flow(self):
        from brain import activepieces_layer as L
        self.assertIn("created", L.flow_create("f1"))
        self.assertIn("trigger", L.trigger_add("f1", "webhook"))
        self.assertIn("action", L.action_add("f1", "send_email"))
        self.assertIn("ran", L.run_flow("f1"))

    def test_activepieces_dispatcher(self):
        from brain import activepieces_layer as L
        self.assertIsNone(L.handle_activepieces("foo bar"))
        self.assertIn("ACTIVEPIECES", L.handle_activepieces("activepieces check"))


if __name__ == "__main__":
    unittest.main()
