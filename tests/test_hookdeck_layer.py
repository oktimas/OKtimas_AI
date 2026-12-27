import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import hookdeck_layer as hk
class T(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_HOOKDECK_AUDIT":str(Path(self.tmp.name)/"a.jsonl")})
        p.start(); self.addCleanup(p.stop)
    def test_info_plan(self):
        self.assertTrue(hk.info()["ok"]); self.assertTrue(hk.plan()["ok"])
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(hk.handle_hookdeck_command("hello"))
        self.assertIn("HOOKDECK", hk.handle_hookdeck_command("hookdeck check"))
        from brain.tool_registry import TOOLS
        self.assertIn("hookdeck", TOOLS)
if __name__=="__main__": unittest.main()
