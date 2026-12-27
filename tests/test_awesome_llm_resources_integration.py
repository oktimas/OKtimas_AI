"""Tests for awesome_llm_resources integration."""

import unittest


class AwesomeLLMResourcesIntegrationTests(unittest.TestCase):
    """Integration tests for Awesome LLM Resources index."""

    def test_is_awesome_llm_resources_available(self):
        from brain.awesome_llm_resources_integration import (
            is_awesome_llm_resources_available,
        )
        self.assertIsInstance(is_awesome_llm_resources_available(), bool)

    def test_get_info(self):
        from brain.awesome_llm_resources_integration import (
            awesome_llm_resources_get_info,
        )
        info = awesome_llm_resources_get_info()
        self.assertEqual(info["name"], "Awesome LLM Resources")
        self.assertGreater(info["total_resources"], 0)

    def test_categories_and_list(self):
        from brain.awesome_llm_resources_integration import (
            awesome_llm_resources_categories,
            awesome_llm_resources_list,
        )
        cats = awesome_llm_resources_categories()
        self.assertIsInstance(cats, dict)
        self.assertIn("papers", cats)
        self.assertGreater(len(awesome_llm_resources_list()), 0)
        self.assertIn("vLLM", awesome_llm_resources_list("serving"))

    def test_search(self):
        from brain.awesome_llm_resources_integration import (
            awesome_llm_resources_search,
        )
        hits = awesome_llm_resources_search("lang")
        self.assertTrue(any("Lang" in h["name"] for h in hits))
        self.assertEqual(awesome_llm_resources_search("zzz-no-match"), [])

    def test_memory_add_and_search(self):
        from brain.awesome_llm_resources_integration import (
            awesome_llm_resources_memory_add,
            awesome_llm_resources_memory_search,
        )
        self.assertIsInstance(
            awesome_llm_resources_memory_add("ref note", "alr_test"), str
        )
        self.assertIsInstance(
            awesome_llm_resources_memory_search("ref", "alr_test"), list
        )


if __name__ == "__main__":
    unittest.main()