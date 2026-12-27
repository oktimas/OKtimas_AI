"""EvoPrompt tests — beeevita/EvoPrompt MIT native port (repo #46)."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import evoprompt_layer as ep


class EvoPromptTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.dict(os.environ, {
            "OKTIMAS_EVOPROMPT_STATE": str(Path(self.tmp.name) / "state.json"),
            "OKTIMAS_EVOPROMPT_AUDIT": str(Path(self.tmp.name) / "audit.jsonl"),
        })
        p.start()
        self.addCleanup(p.stop)
        ep.set_llm(None)
        ep.set_scorer(None)
        self.addCleanup(ep.set_llm, None)
        self.addCleanup(ep.set_scorer, None)

    def test_seed_and_show(self):
        r = ep.seed_population("demo", ["Do the thing.", "Summarize {{text}} as JSON."])
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 2)
        s = ep.show_population("demo")
        self.assertTrue(s["ok"])
        self.assertEqual(s["count"], 2)

    def test_seed_needs_two(self):
        r = ep.seed_population("x", ["only one"])
        self.assertFalse(r["ok"])

    def test_show_missing(self):
        self.assertFalse(ep.show_population("nope")["ok"])

    def test_run_ga(self):
        ep.seed_population("demo", [
            "do stuff",
            "Summarize {{input}} in steps.",
            "Answer clearly."
        ])
        r = ep.run_evolution("demo", algo="ga", steps=2, seed=1)
        self.assertTrue(r["ok"])
        self.assertEqual(r["algo"], "ga")
        self.assertIn("best", r)
        self.assertGreaterEqual(r["after"], 0)

    def test_run_de(self):
        ep.seed_population("demo", [
            "do stuff",
            "Summarize {{input}} in steps.",
            "Answer clearly with format."
        ])
        r = ep.run_evolution("demo", algo="de", steps=2, seed=2)
        self.assertTrue(r["ok"])
        self.assertEqual(r["algo"], "de")

    def test_run_missing_pop(self):
        r = ep.run_evolution("ghost", algo="ga")
        self.assertFalse(r["ok"])

    def test_best(self):
        ep.seed_population("demo", ["weak", "## Task\nDo {{x}} step by step. Output JSON."])
        r = ep.best_prompt("demo")
        self.assertTrue(r["ok"])
        self.assertIn("best", r)
        self.assertGreater(r["best"]["score"], 0)

    def test_custom_scorer_used(self):
        ep.set_scorer(lambda p: 10.0 if "WIN" in p else 1.0)
        ep.seed_population("demo", ["lose", "WIN this"])
        b = ep.best_prompt("demo")["best"]
        self.assertIn("WIN", b["prompt"])
        self.assertEqual(b["score"], 10.0)

    def test_dispatcher(self):
        self.assertIsNone(ep.handle_evoprompt_command("hello"))
        self.assertIn("EVOPROMPT", ep.handle_evoprompt_command("evoprompt check"))
        out = ep.handle_evoprompt_command("evoprompt seed demo :: do x || do y {{input}}")
        self.assertIn("SEED", out)
        out = ep.handle_evoprompt_command("evoprompt show demo")
        self.assertIn("SHOW", out)
        out = ep.handle_evoprompt_command("evoprompt run demo ga 2")
        self.assertIn("RUN", out)
        out = ep.handle_evoprompt_command("evoprompt best demo")
        self.assertIn("BEST", out)
        self.assertIn("history", ep.handle_evoprompt_command("evoprompt history 5").lower())
        self.assertIn("audit", ep.handle_evoprompt_command("evoprompt audit 5").lower())

    def test_dispatcher_errors(self):
        self.assertIn("❌", ep.handle_evoprompt_command("evoprompt seed bad"))
        self.assertIn("❌", ep.handle_evoprompt_command("evoprompt run"))
        self.assertIn("❌", ep.handle_evoprompt_command("evoprompt show"))

    def test_tool_bridge(self):
        self.assertIn("EVOPROMPT", ep.tool_evoprompt("check"))
        r = ep.tool_evoprompt("seed", name="d", prompts="one || two {{x}}")
        self.assertIn("SEED", r)
        r = ep.tool_evoprompt("run", name="d", algo="ga", steps=1)
        self.assertIn("RUN", r)
        r = ep.tool_evoprompt("best", name="d")
        self.assertTrue("[" in r)

    def test_registry(self):
        from brain.tool_registry import TOOLS
        self.assertIn("evoprompt", TOOLS)
        self.assertIn("EvoPrompt", TOOLS["evoprompt"]["desc"])
        self.assertIn("EVOPROMPT", TOOLS["evoprompt"]["func"]("check"))


if __name__ == "__main__":
    unittest.main()
