import json, os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import wikipedia_api_layer as wa

class WApiTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_WAPI_AUDIT":str(Path(self.tmp.name)/"a.jsonl")})
        p.start(); self.addCleanup(p.stop)
    def test_page_sections_links_fallback(self):
        def fake_http(url, timeout=10):
            if "prop=extracts" in url:
                return {"query":{"pages":{"1":{"pageid":1,"title":"Python","extract":"Python is a language.","fullurl":"https://en.wikipedia.org/wiki/Python"}}}}
            if "prop=sections" in url:
                return {"parse":{"sections":[{"line":"History"},{"line":"Syntax"}]}}
            if "prop=links" in url:
                return {"query":{"pages":{"1":{"title":"Python","links":[{"title":"Guido van Rossum"},{"title":"ABC"}]}}}}
            if "prop=langlinks" in url:
                return {"query":{"pages":{"1":{"title":"Python","langlinks":[{"lang":"ur","*":"پائیتھون"}]}}}}
            if "list=categorymembers" in url:
                return {"query":{"categorymembers":[{"title":"Python"},{"title":"Java"}]}}
            return {}
        with patch.object(wa, "_pkg", return_value=None), patch.object(wa, "_http_json", side_effect=fake_http):
            p=wa.page("Python"); self.assertTrue(p["ok"]); self.assertEqual(p["backend"],"api")
            s=wa.sections("Python"); self.assertIn("History", s["sections"])
            l=wa.links("Python"); self.assertIn("Guido van Rossum", l["links"])
            ll=wa.langlinks("Python"); self.assertEqual(ll["langlinks"][0]["lang"],"ur")
            c=wa.category_members("Programming languages"); self.assertIn("Python", c["members"])
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(wa.handle_wapi_command("hello"))
        self.assertIn("WIKIPEDIA-API", wa.handle_wapi_command("wapi check"))
        from brain.tool_registry import TOOLS
        self.assertIn("wapi", TOOLS); self.assertIn("WIKIPEDIA-API", TOOLS["wapi"]["func"]("check"))

if __name__=="__main__": unittest.main()
