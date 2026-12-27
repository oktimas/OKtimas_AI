import json, os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import memmachine_layer as mm

class MemMachineTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_MMEM_STATE":str(Path(self.tmp.name)/"s.json"),"OKTIMAS_MMEM_AUDIT":str(Path(self.tmp.name)/"a.jsonl")})
        p.start(); self.addCleanup(p.stop)
    def test_add_search_context_export(self):
        a=mm.add_memory("episodic","User likes Python automation"); self.assertTrue(a["ok"])
        b=mm.add_memory("profile","Hassan prefers Roman Urdu"); self.assertTrue(b["ok"])
        c=mm.add_memory("working","Current task: integrate MemMachine"); self.assertTrue(c["ok"])
        s=mm.search_memory("Python")
        self.assertTrue(s["ok"]); self.assertGreaterEqual(s["count"],1)
        self.assertEqual(s["items"][0]["type"],"episodic")
        ctx=mm.build_context("MemMachine")
        self.assertTrue(ctx["ok"]); self.assertGreaterEqual(len(ctx["context"]),1)
        types={i["type"] for i in ctx["context"]}
        self.assertIn("working", types)
        out=str(Path(self.tmp.name)/"out.json")
        ex=mm.export_memory(out); self.assertTrue(ex["ok"]); self.assertEqual(ex["count"],3)
        data=json.loads(Path(out).read_text(encoding="utf-8"))
        self.assertEqual(len(data["items"]),3)
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(mm.handle_mmem_command("hello"))
        self.assertIn("MEMMACHINE", mm.handle_mmem_command("mmem check"))
        r=mm.handle_mmem_command("mmem add profile :: Likes safety first")
        self.assertIn("MMEM ADD", r)
        self.assertIn("MMEM SEARCH", mm.handle_mmem_command("mmem search safety"))
        from brain.tool_registry import TOOLS
        self.assertIn("mmem", TOOLS); self.assertIn("MEMMACHINE", TOOLS["mmem"]["func"]("check"))

if __name__=="__main__": unittest.main()
