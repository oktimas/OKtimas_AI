import json
import unittest

from brain.wave_repos_math_reasoning import (
    causal_discover, causal_scm, formal_conjecture, proofnet_format, status,
)


class Wave141160Tests(unittest.TestCase):
    def test_status_counts(self):
        r = status()
        self.assertTrue(r["ok"])
        self.assertEqual(r["counts"]["total"], 20)
        self.assertEqual(r["counts"]["already_integrated"], 17)
        self.assertEqual(r["counts"]["native_added"], 3)

    def test_causal_discover(self):
        data = {"x": [1,2,3,4,5,6], "y": [2,4,6,8,10,12], "z": [1,0,1,0,1,0]}
        r = causal_discover(data=data, alpha=0.3)
        self.assertTrue(r["ok"])
        self.assertTrue(any(e["a"] in ("x","y") and e["b"] in ("x","y") for e in r["edges"]))
        self.assertGreater(len(r["edges"]), 0)

    def test_causal_scm(self):
        r = causal_scm(["A","B","C"], [{"from":"A","to":"B"},{"from":"B","to":"C"}])
        self.assertTrue(r["ok"])
        self.assertEqual(r["roots"], ["A"])
        self.assertEqual(r["parents"]["B"], ["A"])

    def test_formal_conjecture(self):
        r = formal_conjecture("demo", "For all n, n+0=n", assumptions=["n in Nat"])
        self.assertTrue(r["ok"])
        self.assertIn("sorry", r["lean_skeleton"])
        self.assertEqual(r["record"]["name"], "demo")

    def test_proofnet(self):
        r = proofnet_format(problem="P implies P", mode="autoformalize")
        self.assertTrue(r["ok"])
        self.assertEqual(r["mode"], "autoformalize")
        self.assertIn("Lean", r["instruction"])


if __name__ == "__main__":
    unittest.main()
