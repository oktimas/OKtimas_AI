import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import agent_starter_pack_layer as ap

class AgentPackTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_AGENTPACK_STATE":str(Path(self.tmp.name)/"s.json"),"OKTIMAS_AGENTPACK_AUDIT":str(Path(self.tmp.name)/"a.jsonl")})
        p.start(); self.addCleanup(p.stop)
    def test_check_templates(self):
        self.assertIn("AGENT STARTER PACK", ap.check_view())
        r=ap.scaffold("basic-agent"); self.assertTrue(r["ok"]); self.assertIn("agent.py", r["files"])
    def test_checklist(self):
        r=ap.checklist("safety"); self.assertTrue(r["ok"]); self.assertTrue(any("vault" in i.lower() or "secrets" in i.lower() for i in r["items"]))
    def test_unknown(self):
        self.assertFalse(ap.scaffold("nope")["ok"]); self.assertFalse(ap.checklist("nope")["ok"])
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(ap.handle_agentpack_command("hi"))
        self.assertIn("SCAFFOLD", ap.handle_agentpack_command("agentpack scaffold prod-agent"))
        self.assertIn("CHECKLIST", ap.handle_agentpack_command("agentpack checklist cicd"))
        self.assertIn("AGENT STARTER PACK", ap.tool_agentpack("check"))
        from brain.tool_registry import TOOLS
        self.assertIn("agentpack", TOOLS); self.assertIn("AGENT STARTER PACK", TOOLS["agentpack"]["func"]("check"))
if __name__=="__main__": unittest.main()
