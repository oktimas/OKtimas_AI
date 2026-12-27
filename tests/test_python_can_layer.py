import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import python_can_layer as pc

class PyCanTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_PYCAN_AUDIT":str(Path(self.tmp.name)/"a.jsonl")})
        p.start(); self.addCleanup(p.stop)
    def test_template_plan(self):
        t=pc.template(); self.assertIn("can.interface.Bus", t["python"])
        p=pc.plan(); self.assertTrue(p["ok"])
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(pc.handle_pycan_command("hello"))
        self.assertIn("PYTHON-CAN", pc.handle_pycan_command("pycan check"))
        from brain.tool_registry import TOOLS
        self.assertIn("pycan", TOOLS)

if __name__=="__main__": unittest.main()
