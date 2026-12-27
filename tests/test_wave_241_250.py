import unittest
from brain.wave_repos_241_250 import (
    status, quint_spec, apalache_spec, alloy_spec, vampire_prove,
    xstate_machine, minicheck_verify, factscore_claim, alignscore_score,
)

class Wave241250Tests(unittest.TestCase):
    def test_status_counts(self):
        r=status(); self.assertTrue(r["ok"]); self.assertEqual(r["counts"]["total"],10)
        self.assertEqual(r["counts"]["native_added"],8)
        self.assertEqual(r["counts"]["already_integrated"],2)

    def test_quint(self):
        r=quint_spec("type alias Nat = Int"); self.assertTrue(r["ok"]); self.assertEqual(r["op"],"typecheck")

    def test_apalache(self):
        r=apalache_spec("VARIABLE x"); self.assertTrue(r["ok"]); self.assertEqual(r["checker"],"offline")

    def test_alloy(self):
        r=alloy_spec("sig A {}", "run"); self.assertTrue(r["ok"]); self.assertEqual(r["command"],"run")

    def test_vampire(self):
        r=vampire_prove("p => p", mode="fof"); self.assertTrue(r["ok"]); self.assertEqual(r["mode"],"fof")

    def test_xstate(self):
        r=xstate_machine('{"initial":"a"}', event="EVT"); self.assertTrue(r["ok"]); self.assertEqual(r["event"],"EVT")

    def test_minicheck(self):
        r=minicheck_verify("Paris is capital", "Paris is capital of France")
        self.assertTrue(r["ok"]); self.assertIn(r["verdict"], ("SUPPORTED","NEUTRAL","REFUTED"))

    def test_factscore(self):
        r=factscore_claim("Earth is round", "Earth is round; Moon is cheese")
        self.assertTrue(r["ok"]); self.assertEqual(r["factuality_rate"], 0.5)

    def test_alignscore(self):
        r=alignscore_score("the cat sat", "the cat sat on mat")
        self.assertTrue(r["ok"]); self.assertGreaterEqual(r["score"],0.0); self.assertLessEqual(r["score"],1.0)

if __name__=='__main__': unittest.main()
