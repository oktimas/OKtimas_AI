"""Tests for tree_of_thoughts integration."""

import unittest


class TreeOfThoughtsIntegrationTests(unittest.TestCase):
    """Integration tests for Tree of Thoughts."""

    def test_is_tree_of_thoughts_available(self):
        from brain.tree_of_thoughts_integration import is_tree_of_thoughts_available
        self.assertIsInstance(is_tree_of_thoughts_available(), bool)

    def test_tree_of_thoughts_get_info(self):
        from brain.tree_of_thoughts_integration import tree_of_thoughts_get_info
        info = tree_of_thoughts_get_info()
        self.assertIsInstance(info, dict)
        self.assertIn("name", info)
        self.assertIn("strategies", info)

    def test_tree_of_thoughts_plan_bfs(self):
        from brain.tree_of_thoughts_integration import tree_of_thoughts_plan
        plan = tree_of_thoughts_plan("solve puzzle", strategy="bfs", breadth=3, depth=2)
        self.assertEqual(plan["strategy"], "bfs")
        self.assertEqual(len(plan["levels"]), 2)
        self.assertEqual(plan["problem"], "solve puzzle")

    def test_tree_of_thoughts_plan_clamps_and_defaults(self):
        from brain.tree_of_thoughts_integration import tree_of_thoughts_plan
        plan = tree_of_thoughts_plan("x", strategy="nonsense", breadth=99, depth=99)
        self.assertEqual(plan["strategy"], "bfs")   # invalid -> default
        self.assertEqual(plan["breadth"], 8)        # clamped to max
        self.assertEqual(plan["depth"], 8)

    def test_tree_of_thoughts_memory_add_and_search(self):
        from brain.tree_of_thoughts_integration import (
            tree_of_thoughts_memory_add,
            tree_of_thoughts_memory_search,
        )
        self.assertIsInstance(tree_of_thoughts_memory_add("tot trace", "tot_test"), str)
        self.assertIsInstance(tree_of_thoughts_memory_search("tot", "tot_test"), list)


if __name__ == "__main__":
    unittest.main()