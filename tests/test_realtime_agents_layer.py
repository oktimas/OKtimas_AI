import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import realtime_agents_layer as rt

class RTTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_RTAGENTS_STATE":str(Path(self.tmp.name)/"s.json"),"OKTIMAS_RTAGENTS_AUDIT":str(Path(self.tmp.name)/"a.jsonl")})
        p.start(); self.addCleanup(p.stop)
        rt.set_supervisor(None); rt.set_guardrail(None); self.addCleanup(rt.set_supervisor,None); self.addCleanup(rt.set_guardrail,None)
    def test_graph_and_handoff(self):
        g=rt.graph_view("simple"); self.assertIn("greeter", g)
        r=rt.run_message("simple","please write a haiku about python")
        self.assertTrue(r["ok"]); self.assertEqual(r["agent"],"haikuWriter"); self.assertIn("python", r["answer"].lower())
    def test_supervisor_pattern(self):
        r=rt.run_message("chatSupervisor","this is complex check my bill")
        self.assertTrue(r["ok"]); self.assertEqual(r["agent"],"supervisor")
    def test_guardrail_hook(self):
        rt.set_guardrail(lambda a: {"status":"FAIL","reason":"bad"})
        r=rt.run_message("simple","hello"); self.assertEqual(r["guardrail"]["status"],"FAIL")
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(rt.handle_rtagents_command("hi"))
        self.assertIn("RTAGENTS", rt.handle_rtagents_command("rtagents check"))
        self.assertIn("RTAGENTS RUN", rt.handle_rtagents_command("rtagents run simple :: hello"))
        from brain.tool_registry import TOOLS
        self.assertIn("rtagents", TOOLS); self.assertIn("RTAGENTS", TOOLS["rtagents"]["func"]("check"))
if __name__=="__main__": unittest.main()
