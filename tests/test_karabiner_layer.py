import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import karabiner_layer as kb

class KarabinerTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_KARABINER_AUDIT":str(Path(self.tmp.name)/"a.jsonl")})
        p.start(); self.addCleanup(p.stop)
    def test_profile_rule(self):
        p=kb.profile_template("Work"); self.assertTrue(p["ok"]); self.assertEqual(p["profile"]["name"],"Work")
        r=kb.rule_template("caps_lock","escape"); self.assertTrue(r["ok"])
        self.assertEqual(r["rule"]["manipulators"][0]["from"]["key_code"],"caps_lock")
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(kb.handle_karabiner_command("hello"))
        self.assertIn("KARABINER", kb.handle_karabiner_command("karabiner check"))
        from brain.tool_registry import TOOLS
        self.assertIn("karabiner", TOOLS)

if __name__=="__main__": unittest.main()
