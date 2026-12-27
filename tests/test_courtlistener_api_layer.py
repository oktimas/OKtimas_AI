import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import courtlistener_api_layer as cl

class CLTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_COURTLISTENER_AUDIT":str(Path(self.tmp.name)/"a.jsonl")})
        p.start(); self.addCleanup(p.stop)
    def test_search_mock(self):
        fake={"results":[{"caseName":"Roe v. Wade","court":"scotus","dateFiled":"1973-01-22","absolute_url":"/opinion/108713/roe-v-wade/"}]}
        with patch.object(cl, "_http_json", return_value=fake):
            r=cl.search("roe")
            self.assertTrue(r["ok"]); self.assertEqual(r["count"],1)
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(cl.handle_courtlistener_command("hello"))
        self.assertIn("COURTLISTENER", cl.handle_courtlistener_command("courtlistener check"))
        from brain.tool_registry import TOOLS
        self.assertIn("courtlistener", TOOLS)

if __name__=="__main__": unittest.main()
