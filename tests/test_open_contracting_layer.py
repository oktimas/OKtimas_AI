import json, os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import open_contracting_layer as ocds

class OCDSTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_OCDS_AUDIT":str(Path(self.tmp.name)/"a.jsonl")})
        p.start(); self.addCleanup(p.stop)
    def test_template_validate(self):
        t=ocds.template("ocds-test-1"); self.assertTrue(t["ok"])
        pkg=t["package"]; self.assertIn("releases", pkg)
        v=ocds.validate_release_package(pkg); self.assertTrue(v["ok"]); self.assertTrue(v["valid"])
        bad=ocds.validate_release_package({"version":"1.1"}); self.assertFalse(bad["ok"])
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(ocds.handle_ocds_command("hello"))
        self.assertIn("OCDS", ocds.handle_ocds_command("ocds check"))
        from brain.tool_registry import TOOLS
        self.assertIn("ocds", TOOLS); self.assertIn("OCDS", TOOLS["ocds"]["func"]("check"))

if __name__=="__main__": unittest.main()
