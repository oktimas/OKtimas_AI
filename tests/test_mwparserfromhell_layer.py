import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import mwparserfromhell_layer as mwp

SAMPLE = "== History ==\n'''Python''' was created by [[Guido van Rossum]]. {{Infobox language|name=Python}}"

class MwpTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_MWP_AUDIT":str(Path(self.tmp.name)/"a.jsonl")})
        p.start(); self.addCleanup(p.stop)
    def test_parse_fallback(self):
        with patch.object(mwp, "_pkg", return_value=None):
            r=mwp.parse_text(SAMPLE)
            self.assertTrue(r["ok"]); self.assertEqual(r["backend"],"fallback-limited")
            self.assertIn("Infobox language", r["templates"][0])
            self.assertIn("Guido van Rossum", r["links"])
            self.assertIn("History", r["headings"])
            self.assertIn("Python", r["text"])
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(mwp.handle_mwp_command("hello"))
        self.assertIn("MWPARSERFROMHELL", mwp.handle_mwp_command("mwp check"))
        from brain.tool_registry import TOOLS
        self.assertIn("mwp", TOOLS); self.assertIn("MWPARSERFROMHELL", TOOLS["mwp"]["func"]("check"))

if __name__=="__main__": unittest.main()
