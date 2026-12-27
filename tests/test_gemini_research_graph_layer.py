import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import gemini_research_graph_layer as gr

class GResearchTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_GRESEARCH_STATE":str(Path(self.tmp.name)/"s.json"),"OKTIMAS_GRESEARCH_AUDIT":str(Path(self.tmp.name)/"a.jsonl")})
        p.start(); self.addCleanup(p.stop)
        gr.set_llm(None); gr.set_search(None); self.addCleanup(gr.set_llm,None); self.addCleanup(gr.set_search,None)
    def test_run_offline(self):
        r=gr.run_research("what is python", max_loops=2)
        self.assertTrue(r["ok"]); self.assertTrue(r["answer"]); self.assertGreaterEqual(len(r["notes"]),1)
    def test_hooks(self):
        gr.set_search(lambda q:[{"title":"T","url":"https://ex.com","snippet":"python is great"}])
        gr.set_llm(lambda p:"FINAL ANSWER about python")
        r=gr.run_research("python", max_loops=1)
        self.assertIn("FINAL ANSWER", r["answer"]); self.assertEqual(r["citations"][0]["url"],"https://ex.com")
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(gr.handle_gresearch_command("hi"))
        self.assertIn("GEMINI RESEARCH GRAPH", gr.handle_gresearch_command("gresearch check"))
        self.assertIn("GRESEARCH RUN", gr.handle_gresearch_command("gresearch run python 1"))
        self.assertIn("GEMINI RESEARCH GRAPH", gr.tool_gresearch("check"))
        from brain.tool_registry import TOOLS
        self.assertIn("gresearch", TOOLS); self.assertIn("GEMINI RESEARCH GRAPH", TOOLS["gresearch"]["func"]("check"))
if __name__=="__main__": unittest.main()
