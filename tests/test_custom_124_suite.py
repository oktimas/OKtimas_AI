import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.custom_124_tools import (
    MANIFEST_PATH,
    repo_suite_read,
    repo_suite_search,
    repo_suite_status,
)


class Custom124RepoSuiteTests(unittest.TestCase):
    def test_manifest_exists_and_has_unique_repos(self):
        self.assertTrue(os.path.isfile(MANIFEST_PATH))
        status = repo_suite_status()
        self.assertIn("Unique repos : 122", status)
        self.assertIn("Python libs", status)

    def test_search_finds_animation_agent_and_security_repos(self):
        res_anim = repo_suite_search(query="Manim")
        self.assertIn("ManimCommunity/manim", res_anim)

        res_sec = repo_suite_search(category="AI Security")
        self.assertIn("vxcontrol/pentagi", res_sec)

    def test_safe_read_and_traversal_blocked(self):
        blocked = repo_suite_read(repo="obra/superpowers", path="../../etc/passwd")
        self.assertIn("Invalid", blocked)

        # Read README from a present/cloned repo (blader/humanizer or obra/superpowers)
        res = repo_suite_read(repo="blader/humanizer", path="README.md", max_chars=500)
        self.assertIn("blader/humanizer", res)

    def test_registered_in_tool_registry(self):
        from brain.tool_registry import TOOLS

        self.assertIn("repo_suite_status", TOOLS)
        self.assertIn("repo_suite_search", TOOLS)
        self.assertIn("repo_suite_read", TOOLS)


if __name__ == "__main__":
    unittest.main()
