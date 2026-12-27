"""Science batch tests — 21 native research/science ports."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import science_batch as S


class ScienceBatchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        env = {"OKTIMAS_%s_STATE" % r.upper(): str(Path(self.tmp.name) / (r + ".json"))
               for r in S.REPOS}
        p = patch.dict(os.environ, env)
        p.start()
        self.addCleanup(p.stop)

    def test_repos(self):
        self.assertEqual(len(S.REPOS), 21)
        self.assertIn("ai_scientist_v1", S.REPOS)
        self.assertIn("scicode", S.REPOS)

    def test_all_repos_runnable(self):
        for r in S.REPOS:
            with self.subTest(repo=r):
                out = json.loads(S.tool_science("run", text="neural networks",
                                                repo=r).replace("✅ ", ""))
                self.assertTrue(out["ok"], r)

    def test_scientist_v1_v2(self):
        a = S.scientist_v1("graph neural networks")
        self.assertIn("idea", a)
        self.assertEqual(len(a["plan"]), 6)
        b = S.scientist_v2("graph neural networks", 3)
        self.assertEqual(len(b["reviews"]), 3)
        self.assertIn("accepted", b)

    def test_agent_lab_and_researcher(self):
        self.assertEqual(len(S.agent_laboratory("topic")["stages"]), 4)
        r = S.ai_researcher("climate models")
        self.assertIn("hypothesis", r)
        self.assertIn("report", r)

    def test_paper_pipeline(self):
        self.assertIn("sections", S.data_to_paper("accuracy rose 20 percent"))
        s = S.storm("quantum computing")
        self.assertEqual(len(s["outline"]), 5)
        self.assertIn("report", S.open_deep_research("what is X"))

    def test_paper_qa(self):
        r = S.paper_qa("neural networks", [
            "Neural networks learn representations.", "Unrelated cooking recipe."])
        self.assertTrue(r["answer"])
        self.assertGreaterEqual(len(r["citations"]), 1)

    def test_doc_tools(self):
        self.assertTrue(S.arxiv_lookup("see 2301.12345 and 2402.9999")["ids"])
        g = S.grobid_parse("Title\nAuthor\nAbstract text here.\nBody text.")
        self.assertEqual(g["title"], "Title")
        self.assertIn("#", S.marker_convert("Heading\nSome body text")["markdown"])

    def test_evolution(self):
        e = S.openevolve("def f(): return 1", 2)
        self.assertEqual(e["generations"], 2)
        self.assertTrue(e["mutations"])
        a = S.aideml("improve accuracy", 4)
        self.assertGreaterEqual(len(a["ideas"]), 4)

    def test_safety(self):
        self.assertIn("HOLD", S.chemcrow("make explosive compound")["safety"])
        self.assertEqual(S.chemcrow("analyze water")["safety"], "ok")

    def test_benchmarks(self):
        for kind in S.BENCH_TASKS:
            with self.subTest(kind=kind):
                r = S.bench_run(kind, "load data and run model")
                self.assertTrue(r["ok"])
                self.assertGreaterEqual(r["score"], 0)

    def test_catalog(self):
        c = S.tool_science("catalog")
        self.assertIn("research", c)
        self.assertIn("science", c)

    def test_tool_bridge(self):
        self.assertIn("SCIENCE BATCH", S.tool_science("check"))
        self.assertIn("ai_scientist_v1", S.tool_science("repos"))
        self.assertIn("idea", S.tool_science("run", repo="ai_scientist_v1",
                                            text="test topic"))
        self.assertTrue(S.tool_science("bogus").startswith("❌"))

    def test_command_dispatch(self):
        self.assertIsNone(S.handle_science_command("other cmd"))
        self.assertIn("SCIENCE BATCH", S.handle_science_command("science"))
        self.assertIn("idea", S.handle_science_command(
            "science run ai_scientist_v1 neural networks"))


if __name__ == "__main__":
    unittest.main()
