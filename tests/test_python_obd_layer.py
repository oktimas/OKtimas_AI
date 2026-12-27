import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import python_obd_layer as po

class PyObdTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_PYOBD_AUDIT":str(Path(self.tmp.name)/"a.jsonl")})
        p.start(); self.addCleanup(p.stop)
    def test_template_plan(self):
        t=po.template(); self.assertIn("obd.OBD", t["python"])
        p=po.plan(); self.assertTrue(p["ok"])
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(po.handle_pyobd_command("hello"))
        self.assertIn("PYTHON-OBD", po.handle_pyobd_command("pyobd check"))
        from brain.tool_registry import TOOLS
        self.assertIn("pyobd", TOOLS)

if __name__=="__main__": unittest.main()
