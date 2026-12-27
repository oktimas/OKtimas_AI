import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import openfoodfacts_api_layer as off

class OFFTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_OFF_AUDIT":str(Path(self.tmp.name)/"a.jsonl")})
        p.start(); self.addCleanup(p.stop)
    def test_product_mock(self):
        fake={"product":{"product_name":"Milk","brands":"Test","nutriscore_grade":"b","ingredients_text":"milk","quantity":"1L","categories":"Dairy"}}
        with patch.object(off, "_http_json", return_value=fake):
            r=off.product("123")
            self.assertTrue(r["ok"]); self.assertTrue(r["found"]); self.assertEqual(r["product"]["name"],"Milk")
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(off.handle_off_command("hello"))
        self.assertIn("OPENFOODFACTS", off.handle_off_command("off check"))
        from brain.tool_registry import TOOLS
        self.assertIn("offapi", TOOLS)

if __name__=="__main__": unittest.main()
