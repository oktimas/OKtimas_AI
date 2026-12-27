import unittest
from brain.wave_repos_robotics import (
    status, isaac_gym_spec, act_spec, rvt_spec, rt1_spec, droid_spec,
)

class Wave4160RoboticsTests(unittest.TestCase):
    def test_status_counts(self):
        r=status(); self.assertTrue(r["ok"]); self.assertEqual(r["counts"]["total"],20)
        self.assertEqual(r["counts"]["already_integrated"],15)
        self.assertEqual(r["counts"]["native_added"],5)

    def test_isaac_gym(self):
        r=isaac_gym_spec(task="Ant", op="train"); self.assertTrue(r["ok"]); self.assertEqual(r["task"],"Ant")

    def test_act(self):
        r=act_spec(task="pick_cube", op="infer"); self.assertTrue(r["ok"]); self.assertEqual(r["task"],"pick_cube")

    def test_rvt(self):
        r=rvt_spec(task="place_block", op="predict"); self.assertTrue(r["ok"]); self.assertEqual(r["task"],"place_block")

    def test_rt1(self):
        r=rt1_spec(task="open_drawer", op="infer"); self.assertTrue(r["ok"]); self.assertEqual(r["task"],"open_drawer")

    def test_droid(self):
        r=droid_spec(episode="ep001", op="load"); self.assertTrue(r["ok"]); self.assertEqual(r["episode"],"ep001")

if __name__=='__main__': unittest.main()
