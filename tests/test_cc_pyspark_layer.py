import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import cc_pyspark_layer as cc

class CCPySparkTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_CCPYSPARK_AUDIT":str(Path(self.tmp.name)/"a.jsonl"), "OKTIMAS_CC_PYSPARK_DIR":"/tmp/cc-pyspark"})
        p.start(); self.addCleanup(p.stop)
    def test_jobs_and_plan(self):
        r=cc.list_jobs(); self.assertTrue(r["ok"]); self.assertGreaterEqual(r["count"], 5)
        p=cc.build_plan("server_count", "./input/test_warc.txt", "servernames")
        self.assertTrue(p["ok"]); self.assertIn("spark-submit", p["command"])
        self.assertIn("server_count.py", p["command"])
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(cc.handle_ccpyspark_command("hello"))
        self.assertIn("CC-PYSPARK", cc.handle_ccpyspark_command("ccpyspark check"))
        from brain.tool_registry import TOOLS
        self.assertIn("ccpyspark", TOOLS); self.assertIn("CC-PYSPARK", TOOLS["ccpyspark"]["func"]("check"))

if __name__=="__main__": unittest.main()
