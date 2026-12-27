"""OPRO tests — google-deepmind/opro Apache-2.0 native port (repo #47)."""
import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import opro_layer as op

class OPROTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p = patch.dict(os.environ, {
            "OKTIMAS_OPRO_STATE": str(Path(self.tmp.name) / "state.json"),
            "OKTIMAS_OPRO_AUDIT": str(Path(self.tmp.name) / "audit.jsonl"),
        }); p.start(); self.addCleanup(p.stop)
        op.set_llm(None); op.set_scorer(None)
        self.addCleanup(op.set_llm, None); self.addCleanup(op.set_scorer, None)

    def test_seed_and_best(self):
        r = op.seed_task("t", "summarize text clearly", ["do stuff", "Summarize {{text}} step by step as JSON."])
        self.assertTrue(r["ok"]); self.assertEqual(r["count"], 2)
        b = op.best_of("t"); self.assertTrue(b["ok"])
        self.assertGreater(b["best"]["score"], 0)

    def test_seed_requires_objective(self):
        self.assertFalse(op.seed_task("t", "", ["x"])["ok"])

    def test_run_improves_or_keeps(self):
        op.seed_task("t", "answer with clear format", ["bad"])
        r = op.run_opro("t", steps=2, seed=1)
        self.assertTrue(r["ok"])
        self.assertGreaterEqual(r["after"], r["before"])

    def test_meta_prompt(self):
        op.seed_task("t", "solve math", ["show work"])
        m = op.meta_of("t")
        self.assertTrue(m["ok"])
        self.assertIn("Objective: solve math", m["meta"])
        self.assertIn("score=", m["meta"])

    def test_llm_hook(self):
        op.set_llm(lambda meta: "Best solution: answer step by step with format.")
        op.seed_task("t", "answer questions", ["weak"])
        r = op.run_opro("t", steps=1, seed=0)
        self.assertTrue(r["ok"])
        self.assertGreaterEqual(r["after"], r["before"])

    def test_dispatcher(self):
        self.assertIsNone(op.handle_opro_command("hi"))
        self.assertIn("OPRO", op.handle_opro_command("opro check"))
        out = op.handle_opro_command("opro seed t :: summarize clearly || bad || Summarize {{x}} in JSON format.")
        self.assertIn("SEED", out)
        self.assertIn("RUN", op.handle_opro_command("opro run t 2"))
        self.assertIn("BEST", op.handle_opro_command("opro best t"))
        self.assertIn("META", op.handle_opro_command("opro meta t"))
        self.assertIn("history", op.handle_opro_command("opro history 5").lower())

    def test_tool_and_registry(self):
        self.assertIn("OPRO", op.tool_opro("check"))
        op.tool_opro("seed", name="x", objective="be clear", solutions="bad||good clear answer with format")
        r = op.tool_opro("run", name="x", steps=1)
        self.assertIn("OPRO RUN", r)
        from brain.tool_registry import TOOLS
        self.assertIn("opro", TOOLS)
        self.assertIn("OPRO", TOOLS["opro"]["func"]("check"))

if __name__ == "__main__":
    unittest.main()
