import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import decidim_api_layer as dd, consul_democracy_layer as cd

class LayersTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_DECIDIM_AUDIT":str(Path(self.tmp.name)/"d.jsonl"),"OKTIMAS_CONSULDEM_AUDIT":str(Path(self.tmp.name)/"c.jsonl")})
        p.start(); self.addCleanup(p.stop)
    def test_info_plan(self):
        self.assertTrue(dd.info()["ok"]); self.assertTrue(dd.plan()["ok"])
        self.assertTrue(cd.info()["ok"]); self.assertTrue(cd.plan()["ok"])
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(dd.handle_decidim_command("hello"))
        self.assertIn("DECIDIM", dd.handle_decidim_command("decidim check"))
        self.assertIn("CONSUL DEMOCRACY", cd.handle_consuldem_command("consuldem check"))
        from brain.tool_registry import TOOLS
        self.assertIn("decidim", TOOLS); self.assertIn("consuldem", TOOLS)

if __name__=="__main__": unittest.main()
