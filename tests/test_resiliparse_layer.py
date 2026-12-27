import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import resiliparse_layer as rl

HTML = '<html><body><h1>Hello</h1><p>World <a href="https://example.com">link</a></p><script>x</script></body></html>'

class ResilTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_RESIL_AUDIT":str(Path(self.tmp.name)/"a.jsonl")})
        p.start(); self.addCleanup(p.stop)
    def test_html2text_links_lang_fallback(self):
        with patch.object(rl, "_pkg", return_value=None):
            t=rl.html2text(HTML); self.assertTrue(t["ok"]); self.assertIn("Hello", t["text"]); self.assertNotIn("script", t["text"].lower())
            l=rl.extract_links(HTML); self.assertTrue(l["ok"]); self.assertIn("https://example.com", l["links"])
            d=rl.detect_lang("Hello world this is english"); self.assertTrue(d["ok"]); self.assertIn("latin", d["lang"])
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(rl.handle_resil_command("hello"))
        self.assertIn("RESILIPARSE", rl.handle_resil_command("resil check"))
        from brain.tool_registry import TOOLS
        self.assertIn("resil", TOOLS); self.assertIn("RESILIPARSE", TOOLS["resil"]["func"]("check"))

if __name__=="__main__": unittest.main()
