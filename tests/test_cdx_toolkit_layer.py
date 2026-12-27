import json, os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import cdx_toolkit_layer as cdx

class CdxTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_CDX_AUDIT":str(Path(self.tmp.name)/"a.jsonl"), "OKTIMAS_CDX_ENDPOINT":"https://index.example/CC"})
        p.start(); self.addCleanup(p.stop)
    def test_iter_fallback(self):
        fake='{"url":"https://example.com/","timestamp":"20240101000000","status":"200","mime":"text/html","digest":"ABC"}\n'
        with patch.object(cdx, "_pkg", return_value=None), patch.object(cdx, "_http_text", return_value=fake):
            r=cdx.iter_captures("https://example.com", limit=5)
            self.assertTrue(r["ok"]); self.assertEqual(r["backend"],"api"); self.assertEqual(r["count"],1)
            self.assertEqual(r["items"][0]["status"],"200")
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(cdx.handle_cdx_command("hello"))
        self.assertIn("CDX TOOLKIT", cdx.handle_cdx_command("cdx check"))
        from brain.tool_registry import TOOLS
        self.assertIn("cdx", TOOLS); self.assertIn("CDX TOOLKIT", TOOLS["cdx"]["func"]("check"))

if __name__=="__main__": unittest.main()
