import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import cypress_layer as cy

class CypressTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_CYPRESS_AUDIT":str(Path(self.tmp.name)/"a.jsonl")})
        p.start(); self.addCleanup(p.stop)
    def test_template_plan(self):
        t=cy.template("https://example.com"); self.assertTrue(t["ok"]); self.assertIn("cy.visit", t["spec"])
        p=cy.plan("https://example.com"); self.assertTrue(p["ok"])
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(cy.handle_cypress_command("hello"))
        self.assertIn("CYPRESS", cy.handle_cypress_command("cypress check"))
        from brain.tool_registry import TOOLS
        self.assertIn("cypress", TOOLS)

if __name__=="__main__": unittest.main()
