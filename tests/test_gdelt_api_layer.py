import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import gdelt_api_layer as gd

class GdeltTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_GDELT_AUDIT":str(Path(self.tmp.name)/"a.jsonl")})
        p.start(); self.addCleanup(p.stop)
    def test_doc_mock(self):
        fake={"articles":[{"title":"Test","url":"https://example.com","seendate":"20261205T000000Z","domain":"example.com","sourcecountry":"US"}]}
        with patch.object(gd, "_http_json", return_value=fake):
            r=gd.doc_search("pakistan")
            self.assertTrue(r["ok"]); self.assertEqual(r["count"],1)
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(gd.handle_gdelt_command("hello"))
        self.assertIn("GDELT", gd.handle_gdelt_command("gdelt check"))
        from brain.tool_registry import TOOLS
        self.assertIn("gdelt", TOOLS)

if __name__=="__main__": unittest.main()
