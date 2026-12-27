"""FunSearch tests — google-deepmind/funsearch Apache-2.0 native port (#48)."""
import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import funsearch_layer as fs

class FunSearchTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {
            "OKTIMAS_FUNSEARCH_STATE": str(Path(self.tmp.name)/"state.json"),
            "OKTIMAS_FUNSEARCH_AUDIT": str(Path(self.tmp.name)/"audit.jsonl"),
        }); p.start(); self.addCleanup(p.stop)
        fs.set_llm(None); fs.set_scorer(None)
        self.addCleanup(fs.set_llm,None); self.addCleanup(fs.set_scorer,None)

    def test_seed_and_best(self):
        r=fs.seed("p", "def solve(x):\n    return x+1\n")
        self.assertTrue(r["ok"])
        b=fs.best_of("p"); self.assertTrue(b["ok"]); self.assertIn("def solve", b["best"]["code"])

    def test_seed_requires_code(self):
        self.assertFalse(fs.seed("p","")["ok"])

    def test_run(self):
        fs.seed("p","def solve(x):\n    return x\n")
        r=fs.run_search("p", steps=2, seed_n=1)
        self.assertTrue(r["ok"]); self.assertIn("best", r)

    def test_show_missing(self):
        self.assertFalse(fs.show("nope")["ok"])

    def test_scorer_hook(self):
        fs.set_scorer(lambda code: 9.9 if "magic" in code else 1.0)
        fs.seed("p","def solve(x):\n    return magic(x)\n")
        b=fs.best_of("p"); self.assertEqual(b["best"]["score"], 9.9)

    def test_dispatcher(self):
        self.assertIsNone(fs.handle_funsearch_command("hello"))
        self.assertIn("FUNSEARCH", fs.handle_funsearch_command("funsearch check"))
        self.assertIn("SEED", fs.handle_funsearch_command("funsearch seed p :: def solve(x):\n    return x\n"))
        self.assertIn("RUN", fs.handle_funsearch_command("funsearch run p 1"))
        self.assertIn("BEST", fs.handle_funsearch_command("funsearch best p"))
        self.assertIn("SHOW", fs.handle_funsearch_command("funsearch show p"))

    def test_tool_registry(self):
        self.assertIn("FUNSEARCH", fs.tool_funsearch("check"))
        fs.tool_funsearch("seed", name="q", code="def f():\n    return 1\n")
        self.assertIn("RUN", fs.tool_funsearch("run", name="q", steps=1))
        from brain.tool_registry import TOOLS
        self.assertIn("funsearch", TOOLS)
        self.assertIn("FUNSEARCH", TOOLS["funsearch"]["func"]("check"))

if __name__ == "__main__":
    unittest.main()
