"""OpenEvolve tests — algorithmicsuperintelligence/openevolve Apache-2.0 port (#49 upgrade)."""
import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import openevolve_layer as oe

class OpenEvolveTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {
            "OKTIMAS_OPENEVOLVE_STATE": str(Path(self.tmp.name)/"state.json"),
            "OKTIMAS_OPENEVOLVE_AUDIT": str(Path(self.tmp.name)/"audit.jsonl"),
        }); p.start(); self.addCleanup(p.stop)
        oe.set_llm(None); oe.set_scorer(None)
        self.addCleanup(oe.set_llm,None); self.addCleanup(oe.set_scorer,None)

    def test_seed_and_best(self):
        r=oe.seed("p","def solve(x):\n    return x+1\n", islands=2)
        self.assertTrue(r["ok"]); self.assertEqual(r["islands"],2)
        b=oe.best_of("p"); self.assertTrue(b["ok"]); self.assertIn("def solve", b["best"]["code"])

    def test_run(self):
        oe.seed("p","def solve(x):\n    return x\n", islands=2)
        r=oe.run_evolve("p", steps=2, islands=2, seed_n=1)
        self.assertTrue(r["ok"]); self.assertIn("best", r); self.assertGreaterEqual(r["elites"],1)

    def test_show_missing(self):
        self.assertFalse(oe.show("nope")["ok"])

    def test_dispatcher(self):
        self.assertIsNone(oe.handle_openevolve_command("hi"))
        self.assertIn("OPENEVOLVE", oe.handle_openevolve_command("openevolve check"))
        self.assertIn("SEED", oe.handle_openevolve_command("openevolve seed p :: def f():\n    return 1\n"))
        self.assertIn("RUN", oe.handle_openevolve_command("openevolve run p 1 2"))
        self.assertIn("BEST", oe.handle_openevolve_command("openevolve best p"))

    def test_tool_registry(self):
        self.assertIn("OPENEVOLVE", oe.tool_openevolve("check"))
        from brain.tool_registry import TOOLS
        self.assertIn("openevolve", TOOLS)
        self.assertIn("OPENEVOLVE", TOOLS["openevolve"]["func"]("check"))

    def test_science_batch_upgrade_compat(self):
        from brain.science_batch import openevolve as sb
        r=sb("def solve(x):\n    return x\n", generations=1)
        self.assertTrue(r["ok"]); self.assertIn("best", r); self.assertIn("generations", r)

if __name__ == "__main__":
    unittest.main()
