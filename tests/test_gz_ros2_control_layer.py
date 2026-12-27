import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import gz_ros2_control_layer as gz

class GzRos2ControlTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p=patch.dict(os.environ, {"OKTIMAS_GZROS2CONTROL_AUDIT":str(Path(self.tmp.name)/"a.jsonl")})
        p.start(); self.addCleanup(p.stop)
    def test_template_plan(self):
        t=gz.template(); self.assertIn("gz_ros2_control/GazeboSimSystem", t["urdf_snippet"])
        p=gz.plan(); self.assertTrue(p["ok"])
    def test_dispatcher_tool_registry(self):
        self.assertIsNone(gz.handle_gzros2control_command("hello"))
        self.assertIn("GZ_ROS2_CONTROL", gz.handle_gzros2control_command("gzros2control check"))
        from brain.tool_registry import TOOLS
        self.assertIn("gzros2control", TOOLS)

if __name__=="__main__": unittest.main()
