import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import selenium_web_layer as sw

class SeleniumWebTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_SELENIUM_AUDIT":str(Path(self.tmp.name)/"a.jsonl")})
        p.start(); self.addCleanup(p.stop)
    def test_template_plan(self):
        t=sw.template("https://example.com"); self.assertTrue(t["ok"]); self.assertIn("webdriver.Chrome()", t["python"])
        p=sw.plan("https://example.com"); self.assertTrue(p["ok"]); self.assertIn("quit driver", p["steps"])
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(sw.handle_selenium_command("hello"))
        self.assertIn("SELENIUM", sw.handle_selenium_command("selenium check"))
        from brain.tool_registry import TOOLS
        self.assertIn("selenium", TOOLS)

if __name__=="__main__": unittest.main()
