import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import seleniumlibrary_layer as sl

class SelLibTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_SELLIB_AUDIT":str(Path(self.tmp.name)/"a.jsonl")})
        p.start(); self.addCleanup(p.stop)
    def test_template_keywords(self):
        t=sl.template("https://example.com"); self.assertTrue(t["ok"]); self.assertIn("SeleniumLibrary", t["robot"])
        k=sl.keywords(); self.assertIn("Open Browser", k["keywords"])
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(sl.handle_sellib_command("hello"))
        self.assertIn("SELENIUMLIBRARY", sl.handle_sellib_command("sellib check"))
        from brain.tool_registry import TOOLS
        self.assertIn("sellib", TOOLS)

if __name__=="__main__": unittest.main()
