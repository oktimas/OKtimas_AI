"""Tests for awesome_agents integration."""

import unittest


class AwesomeAgentsIntegrationTests(unittest.TestCase):
    """Integration tests for awesome-agents index."""

    def test_is_awesome_agents_available(self):
        from brain.awesome_agents_integration import is_awesome_agents_available
        self.assertIsInstance(is_awesome_agents_available(), bool)

    def test_awesome_agents_get_info(self):
        from brain.awesome_agents_integration import awesome_agents_get_info
        info = awesome_agents_get_info()
        self.assertIsInstance(info, dict)
        self.assertEqual(info["name"], "awesome-agents")
        self.assertGreater(info["total_resources"], 0)

    def test_awesome_agents_get_categories(self):
        from brain.awesome_agents_integration import awesome_agents_get_categories
        cats = awesome_agents_get_categories()
        self.assertIsInstance(cats, dict)
        self.assertIn("frameworks", cats)

    def test_awesome_agents_list_and_filter(self):
        from brain.awesome_agents_integration import awesome_agents_list
        everything = awesome_agents_list()
        self.assertIsInstance(everything, list)
        self.assertGreater(len(everything), 0)
        frameworks = awesome_agents_list("frameworks")
        self.assertIn("LangGraph", frameworks)

    def test_awesome_agents_search(self):
        from brain.awesome_agents_integration import awesome_agents_search
        hits = awesome_agents_search("lang")
        self.assertIsInstance(hits, list)
        self.assertTrue(any("Lang" in h["name"] for h in hits))
        self.assertEqual(awesome_agents_search("zzz-no-match"), [])


if __name__ == "__main__":
    unittest.main()