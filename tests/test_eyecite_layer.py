import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import eyecite_layer as ec

TEXT = "See Roe v. Wade, 410 U.S. 113 (1973) and 347 U.S. 483."

class EyeTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_EYECITE_AUDIT":str(Path(self.tmp.name)/"a.jsonl")})
        p.start(); self.addCleanup(p.stop)
    def test_find_clean_fallback(self):
        with patch.object(ec, "_pkg", return_value=None):
            r=ec.find_citations(TEXT)
            self.assertTrue(r["ok"]); self.assertGreaterEqual(r["count"],1)
            joined=" ".join(c["text"] for c in r["citations"])
            self.assertIn("410 U.S. 113", joined)
            c=ec.clean_text("A   B\nC"); self.assertEqual(c["text"], "A B C")
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(ec.handle_eyecite_command("hello"))
        self.assertIn("EYECITE", ec.handle_eyecite_command("eyecite check"))
        from brain.tool_registry import TOOLS
        self.assertIn("eyecite", TOOLS); self.assertIn("EYECITE", TOOLS["eyecite"]["func"]("check"))

if __name__=="__main__": unittest.main()
