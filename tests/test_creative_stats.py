"""Tests for brain.creative_stats module."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import creative_stats as cs


class CreativeStatsTests(unittest.TestCase):
    def test_catalog(self):
        c = cs.catalog()
        self.assertIn("statsmodels", c)
        self.assertIn("excalidraw", c)
        self.assertGreaterEqual(len(c), 15)

    def test_find(self):
        hits = cs.find("jupyter")
        self.assertTrue(any(h["key"] == "jupyter" for h in hits))

    def test_descriptive_stats(self):
        s = cs.descriptive_stats([1, 2, 3, 4, 5])
        self.assertEqual(s["n"], 5)
        self.assertAlmostEqual(s["mean"], 3.0)
        self.assertAlmostEqual(s["median"], 3.0)
        self.assertEqual(cs.descriptive_stats([]), {})

    def test_recipe_search(self):
        r = cs.recipe_search("chicken biryani")
        self.assertIn("candidate_sites", r)

    def test_presentation_outline(self):
        d = cs.presentation_outline("AI", ["intro", "demo"])
        self.assertEqual(len(d["slides"]), 4)
        self.assertEqual(d["slides"][0]["type"], "title-slide")

    def test_register_capability(self):
        cap = cs.register_capability()
        self.assertTrue(cap["available"])


if __name__ == "__main__":
    unittest.main()
