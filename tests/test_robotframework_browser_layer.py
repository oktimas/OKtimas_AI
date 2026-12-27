import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import robotframework_browser_layer as rb

class RFBrowserTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_RFBROWSER_AUDIT":str(Path(self.tmp.name)/"a.jsonl")})
        p.start(); self.addCleanup(p.stop)
    def test_template_keywords(self):
        t=rb.template("https://example.com"); self.assertTrue(t["ok"]); self.assertIn("Browser", t["robot"])
        k=rb.keywords(); self.assertIn("New Page", k["keywords"])
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(rb.handle_rfbrowser_command("hello"))
        self.assertIn("RF BROWSER", rb.handle_rfbrowser_command("rfbrowser check"))
        from brain.tool_registry import TOOLS
        self.assertIn("rfbrowser", TOOLS)

if __name__=="__main__": unittest.main()
