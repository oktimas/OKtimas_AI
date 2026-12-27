import unittest
from brain.wave_repos_pretrain_safety import status, compute_optimal_tts_plan, omnisafe_spec

class Wave181200Tests(unittest.TestCase):
    def test_status(self):
        r=status(); self.assertTrue(r['ok']); self.assertEqual(r['counts']['total'],20); self.assertEqual(r['counts']['native_added'],2)
    def test_tts(self):
        r=compute_optimal_tts_plan('solve x', budget=5, strategy='majority')
        self.assertTrue(r['ok']); self.assertEqual(r['budget'],5); self.assertEqual(r['plan']['select'],'score_or_vote')
    def test_omnisafe(self):
        r=omnisafe_spec(task='SafetyPointGoal1-v0', algo='PPOLag', cost_limit=10)
        self.assertTrue(r['ok']); self.assertEqual(r['spec']['algorithm'],'PPOLag')

if __name__=='__main__': unittest.main()
