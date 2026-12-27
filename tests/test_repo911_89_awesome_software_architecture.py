"""repo911 #89 — awesome-software-architecture: shared-core contract test (generated)."""
import unittest

from brain.repo911_89_awesome_software_architecture import info, tool_catalog, tool_probe


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x["number"], 89)
        self.assertIsInstance(x["license"], str)
        self.assertTrue(x["approval_required"])
        self.assertTrue(x["no_implicit_llm_call"])

    def test_read_without_approval_is_refused(self):
        x = tool_catalog(approved=False)
        self.assertFalse(x["ok"])
        self.assertIn("approved", x["error"])

    def test_catalog_is_clean_either_way(self):
        x = tool_catalog(approved=True, limit=5)
        self.assertIn("ok", x)
        if not x["ok"]:
            self.assertTrue("clone" in x["error"] or "README" in x["error"]
                            or "no README" in x["error"])

    def test_probe_is_clean(self):
        x = tool_probe(approved=True)
        self.assertIn("ok", x)
