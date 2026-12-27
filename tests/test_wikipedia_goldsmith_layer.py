import json, os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import wikipedia_goldsmith_layer as gw

class GWikiTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_GWIKI_AUDIT":str(Path(self.tmp.name)/"a.jsonl")})
        p.start(); self.addCleanup(p.stop)
    def test_search_summary_page_fallback(self):
        def fake_http(url, timeout=10):
            if "opensearch" in url:
                return ["Python", ["Python (programming language)", "Pythonidae"], [], []]
            if "rest_v1/page/summary" in url:
                return {"title":"Python (programming language)","extract":"Python is a programming language.","content_urls":{"desktop":{"page":"https://en.wikipedia.org/wiki/Python_(programming_language)"}}}
            if "geosearch" in url:
                return {"query":{"geosearch":[{"title":"Lahore Fort"},{"title":"Badshahi Mosque"}]}}
            return {}
        with patch.object(gw, "_pkg", return_value=None), patch.object(gw, "_http_json", side_effect=fake_http):
            s=gw.search("Python")
            self.assertTrue(s["ok"]); self.assertEqual(s["backend"],"api")
            self.assertIn("Python (programming language)", s["results"])
            sm=gw.summary("Python (programming language)")
            self.assertTrue(sm["ok"]); self.assertIn("programming language", sm["summary"])
            pg=gw.page_info("Python (programming language)")
            self.assertTrue(pg["ok"]); self.assertEqual(pg["title"],"Python (programming language)")
            geo=gw.geosearch(31.5,74.3)
            self.assertTrue(geo["ok"]); self.assertIn("Lahore Fort", geo["results"])
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(gw.handle_gwiki_command("hello"))
        self.assertIn("GOLDSMITH WIKIPEDIA", gw.handle_gwiki_command("gwiki check"))
        from brain.tool_registry import TOOLS
        self.assertIn("gwiki", TOOLS); self.assertIn("GOLDSMITH WIKIPEDIA", TOOLS["gwiki"]["func"]("check"))

if __name__=="__main__": unittest.main()
