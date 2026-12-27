import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import mealie_api_layer, tandoor_api_layer, honcho_api_layer, legalbench_layer, lexnlp_layer, agenttuning_layer, cerebrum_layer

class BlockedCleanroomTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {k:str(Path(self.tmp.name)/f"{k}.jsonl") for k in ["OKTIMAS_MEALIE_API_AUDIT","OKTIMAS_TANDOOR_API_AUDIT","OKTIMAS_HONCHO_API_AUDIT","OKTIMAS_LEGALBENCH_AUDIT","OKTIMAS_LEXNLP_AUDIT","OKTIMAS_AGENTTUNING_AUDIT","OKTIMAS_CEREBRUM_AUDIT"]})
        p.start(); self.addCleanup(p.stop)
    def test_info_plan(self):
        for m in [mealie_api_layer,tandoor_api_layer,honcho_api_layer,legalbench_layer,lexnlp_layer,agenttuning_layer,cerebrum_layer]:
            self.assertTrue(m.info()["ok"])
            self.assertTrue(m.plan()["ok"])
    def test_dispatcher_tool_registry(self):
        self.assertIn("MEALIE", mealie_api_layer.handle_mealie_command("mealie check"))
        self.assertIn("TANDOOR", tandoor_api_layer.handle_tandoor_command("tandoor check"))
        self.assertIn("HONCHO", honcho_api_layer.handle_honcho_command("honcho check"))
        self.assertIn("LEGALBENCH", legalbench_layer.handle_legalbench_command("legalbench check"))
        self.assertIn("LEXNLP", lexnlp_layer.handle_lexnlp_command("lexnlp check"))
        self.assertIn("AGENTTUNING", agenttuning_layer.handle_agenttuning_command("agenttuning check"))
        self.assertIn("CEREBRUM", cerebrum_layer.handle_cerebrum_command("cerebrum check"))
        from brain.tool_registry import TOOLS
        for k in ["mealie","tandoor","honcho","legalbench","lexnlp","agenttuning","cerebrum"]:
            self.assertIn(k, TOOLS)

if __name__=="__main__": unittest.main()
