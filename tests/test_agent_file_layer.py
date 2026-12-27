import json, os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import agent_file_layer as af

class AgentFileTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_AGENTFILE_STATE":str(Path(self.tmp.name)/"s.json"),"OKTIMAS_AGENTFILE_AUDIT":str(Path(self.tmp.name)/"a.jsonl")})
        p.start(); self.addCleanup(p.stop)
    def test_export_validate_load_summary(self):
        out=str(Path(self.tmp.name)/"demo.af")
        r=af.export_af("demo", out, system="You are demo")
        self.assertTrue(r["ok"]); self.assertTrue(Path(out).exists())
        data=json.loads(Path(out).read_text(encoding="utf-8"))
        v=af.validate_af(data); self.assertTrue(v["ok"])
        s=af.summarize_af(data); self.assertEqual(s["name"],"demo")
        l=af.load_af(out); self.assertTrue(l["ok"]); self.assertEqual(l["summary"]["name"],"demo")
    def test_validate_errors(self):
        v=af.validate_af({"foo":1}); self.assertFalse(v["ok"]); self.assertTrue(v["errors"])
    def test_dispatcher_tool_registry(self):
        out=str(Path(self.tmp.name)/"d.af")
        af.export_af("d2", out)
        self.assertIsNone(af.handle_agentfile_command("hi"))
        self.assertIn("AGENT FILE", af.handle_agentfile_command("agentfile check"))
        self.assertIn("VALIDATE", af.handle_agentfile_command(f"agentfile validate {out}"))
        self.assertIn("SUMMARY", af.handle_agentfile_command(f"agentfile summary {out}"))
        from brain.tool_registry import TOOLS
        self.assertIn("agentfile", TOOLS); self.assertIn("AGENT FILE", TOOLS["agentfile"]["func"]("check"))
if __name__=="__main__": unittest.main()
