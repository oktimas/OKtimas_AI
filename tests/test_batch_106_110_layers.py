import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import webdriverio_layer as wdio, testcafe_layer as tc, taiko_layer as taiko, gauge_layer as gauge, cucumber_js_layer as cjs

class Batch106110Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.p=patch.dict(os.environ, {
            "OKTIMAS_WDIO_AUDIT":str(Path(self.tmp.name)/"wdio.jsonl"),
            "OKTIMAS_TESTCAFE_AUDIT":str(Path(self.tmp.name)/"tc.jsonl"),
            "OKTIMAS_TAIKO_AUDIT":str(Path(self.tmp.name)/"taiko.jsonl"),
            "OKTIMAS_GAUGE_AUDIT":str(Path(self.tmp.name)/"gauge.jsonl"),
            "OKTIMAS_CUCUMBERJS_AUDIT":str(Path(self.tmp.name)/"cjs.jsonl"),
        }); self.p.start(); self.addCleanup(self.p.stop)
    def test_templates_and_plans(self):
        self.assertIn("browser.url", wdio.template("https://x.com")["spec"])
        self.assertIn("fixture", tc.template("https://x.com")["spec"])
        self.assertIn("openBrowser", taiko.template("https://x.com")["spec"])
        self.assertIn("Scenario", gauge.template("My Spec")["spec"])
        self.assertIn("Feature:", cjs.template("My Feature")["feature"])
        self.assertTrue(wdio.plan("https://x.com")["ok"])
    def test_dispatcher_tool_registry(self):
        self.assertIn("WEBDRIVERIO", wdio.handle_wdio_command("wdio check"))
        self.assertIn("TESTCAFE", tc.handle_testcafe_command("testcafe check"))
        self.assertIn("TAIKO", taiko.handle_taiko_command("taiko check"))
        self.assertIn("GAUGE", gauge.handle_gauge_command("gauge check"))
        self.assertIn("CUCUMBER-JS", cjs.handle_cucumberjs_command("cucumberjs check"))
        from brain.tool_registry import TOOLS
        for k in ["wdio","testcafe","taiko","gauge","cucumberjs"]:
            self.assertIn(k, TOOLS)

if __name__=="__main__": unittest.main()
