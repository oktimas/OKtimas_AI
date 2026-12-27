import json, os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import agent_lightning_layer as agl

class AGLTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_AGL_STATE":str(Path(self.tmp.name)/"s.json"),"OKTIMAS_AGL_AUDIT":str(Path(self.tmp.name)/"a.jsonl")})
        p.start(); self.addCleanup(p.stop)
    def test_rollout_lifecycle(self):
        r=agl.start_rollout("demo"); rid=r["rollout"]
        self.assertTrue(r["ok"])
        self.assertTrue(agl.add_span(rid,"tool:search")["ok"])
        self.assertTrue(agl.set_reward(rid, 0.8, "good")["ok"])
        e=agl.end_rollout(rid); self.assertTrue(e["ok"]); self.assertEqual(e["spans"],1)
        sh=agl.show_rollout(rid); self.assertEqual(sh["rollout"]["reward"]["score"],0.8)
        out=str(Path(self.tmp.name)/"out.jsonl")
        ex=agl.export_jsonl(out); self.assertTrue(ex["ok"]); self.assertEqual(ex["rows"],1)
        line=json.loads(Path(out).read_text(encoding="utf-8").strip())
        self.assertEqual(line["rollout_id"], rid)
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(agl.handle_agl_command("hi"))
        self.assertIn("AGENT LIGHTNING", agl.handle_agl_command("agl check"))
        st=agl.handle_agl_command("agl start demo"); rid=st.split("rollout=")[1].split()[0]
        self.assertIn("SPAN", agl.handle_agl_command(f"agl span {rid} :: did thing"))
        self.assertIn("REWARD", agl.handle_agl_command(f"agl reward {rid} 1.0 ok"))
        self.assertIn("END", agl.handle_agl_command(f"agl end {rid}"))
        from brain.tool_registry import TOOLS
        self.assertIn("agl", TOOLS); self.assertIn("AGENT LIGHTNING", TOOLS["agl"]["func"]("check"))
if __name__=="__main__": unittest.main()
