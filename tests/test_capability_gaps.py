"""Capability gaps tests — triggers/plugins/deploy, dry-run gated."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import capability_gaps as G


class CapabilityGapsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.dict(os.environ, {
            "OKTIMAS_GAPS_STATE": str(Path(self.tmp.name) / "state.json")})
        p.start()
        self.addCleanup(p.stop)

    def test_check_stats(self):
        self.assertIn("CAPABILITY GAPS", G.check_view())
        self.assertEqual(G.stats()["version"], "1.0.0-oktimas-port")

    def test_trigger_add_validation(self):
        self.assertTrue(G.trigger_add("on_fail", "test_fail", "notify")["ok"])
        self.assertFalse(G.trigger_add("", "test_fail", "x")["ok"])
        self.assertFalse(G.trigger_add("bad", "bogus", "x")["ok"])

    def test_trigger_fire_dry_run(self):
        G.trigger_add("on_fail", "test_fail", "notify", "unit")
        r = G.trigger_fire("test_fail", "unit suite failed")
        self.assertTrue(r["ok"])
        self.assertEqual(r["matched"][0]["trigger"], "on_fail")
        self.assertFalse(r["matched"][0]["executed"])
        self.assertEqual(r["mode"], "dry-run")
        self.assertEqual(G.load()["triggers"]["on_fail"]["fired"], 1)

    def test_trigger_condition_filter(self):
        G.trigger_add("only_x", "file_change", "rebuild", "secret")
        r = G.trigger_fire("file_change", "unrelated file")
        self.assertEqual(r["matched"], [])

    def test_plugin_store(self):
        self.assertTrue(G.plugin_add("mytool", "tool", '{"name":"x"}')["ok"])
        self.assertFalse(G.plugin_add("x", "bogus")["ok"])
        self.assertTrue(G.plugin_set("mytool", True)["ok"])
        self.assertFalse(G.plugin_set("missing", True)["ok"])
        self.assertTrue(G.plugin_list()[0]["enabled"])

    def test_deploy_plan(self):
        r = G.deploy_plan("launch v2")
        self.assertEqual(len(r["steps"]), 6)
        self.assertIn("PLAN ONLY", r["mode"])
        self.assertEqual(r["steps"][-1]["name"], "rollback")
        self.assertTrue(G.deploy_target("local", "path=.")["ok"])
        self.assertFalse(G.deploy_target("bogus")["ok"])

    def test_tool_bridge(self):
        self.assertIn("CAPABILITY GAPS", G.tool_gaps("check"))
        self.assertIn("on_fail", G.tool_gaps("trigger", text="add",
                                             payload="on_fail|test_fail|notify"))
        self.assertIn("matched", G.tool_gaps("trigger", text="fire",
                                             name="test_fail"))
        self.assertIn("mytool", G.tool_gaps("plugin", text="add", name="mytool"))
        self.assertIn("steps", G.tool_gaps("deploy", text="plan"))
        self.assertTrue(G.tool_gaps("bogus").startswith("❌"))

    def test_never_raises(self):
        for op in ("check", "stats", "triggers", "trigger", "plugins",
                   "plugin", "deploy", "audit"):
            with self.subTest(op=op):
                out = G.tool_gaps(op, text="x")
                self.assertIsInstance(out, str)
                self.assertTrue(out)

    def test_command_dispatch(self):
        self.assertIsNone(G.handle_gaps_command("other cmd"))
        self.assertIn("CAPABILITY GAPS", G.handle_gaps_command("gaps"))
        self.assertIn("steps", G.handle_gaps_command("gaps deploy plan"))


if __name__ == "__main__":
    unittest.main()
