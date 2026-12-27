import unittest
from brain.wave_repos_381_400 import (
    status, capa_spec,
)

class Wave381400Tests(unittest.TestCase):
    def test_status_counts(self):
        r=status(); self.assertTrue(r["ok"]); self.assertEqual(r["counts"]["total"],19)
        self.assertEqual(r["counts"]["already_integrated"],18)
        self.assertEqual(r["counts"]["native_added"],1)

    def test_capa(self):
        r=capa_spec(sample="sample.exe", op="analyze"); self.assertTrue(r["ok"]); self.assertEqual(r["sample"],"sample.exe")

if __name__=='__main__': unittest.main()
