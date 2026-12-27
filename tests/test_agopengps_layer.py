import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import agopengps_layer as ag
class T(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_AGOPENGPS_AUDIT":str(Path(self.tmp.name)/"a.jsonl")})
        p.start(); self.addCleanup(p.stop)
    def test_info_plan(self):
        self.assertTrue(ag.info()["ok"]); self.assertTrue(ag.plan()["ok"])
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(ag.handle_agopengps_command("hello"))
        self.assertIn("AGOPENGPS", ag.handle_agopengps_command("agopengps check"))
        from brain.tool_registry import TOOLS
        self.assertIn("agopengps", TOOLS)
if __name__=="__main__": unittest.main()
