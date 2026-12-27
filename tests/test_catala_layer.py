import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import catala_layer as ca

class CatalaTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_CATALA_AUDIT":str(Path(self.tmp.name)/"a.jsonl")})
        p.start(); self.addCleanup(p.stop)
    def test_info_plan(self):
        i=ca.info(); self.assertTrue(i["ok"]); self.assertEqual(i["license"],"Apache-2.0")
        p=ca.build_plan("tax.catala_en", "IncomeTax")
        self.assertTrue(p["ok"]); self.assertIn("catala", p["command"]); self.assertIn("IncomeTax", p["command"])
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(ca.handle_catala_command("hello"))
        self.assertIn("CATALA", ca.handle_catala_command("catala check"))
        from brain.tool_registry import TOOLS
        self.assertIn("catala", TOOLS); self.assertIn("CATALA", TOOLS["catala"]["func"]("check"))

if __name__=="__main__": unittest.main()
