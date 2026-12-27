import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import dbpedia_sparql_layer as dbp

class DBPTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_DBPEDIA_AUDIT":str(Path(self.tmp.name)/"a.jsonl")})
        p.start(); self.addCleanup(p.stop)
    def test_sparql_mock(self):
        fake={"results":{"bindings":[{"name":{"type":"literal","value":"Pakistan"}}]}}
        with patch.object(dbp, "_http_json", return_value=fake):
            r=dbp.run_sparql("SELECT ?name WHERE { ?x ?y ?z } LIMIT 1")
            self.assertTrue(r["ok"]); self.assertEqual(r["count"],1)
            self.assertEqual(r["rows"][0]["name"]["value"],"Pakistan")
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(dbp.handle_dbpedia_command("hello"))
        self.assertIn("DBPEDIA", dbp.handle_dbpedia_command("dbpedia check"))
        from brain.tool_registry import TOOLS
        self.assertIn("dbpedia", TOOLS); self.assertIn("DBPEDIA", TOOLS["dbpedia"]["func"]("check"))

if __name__=="__main__": unittest.main()
