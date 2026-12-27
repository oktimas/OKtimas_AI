# -*- coding: utf-8 -*-
"""Tests for repo_by_repo deep-integration engine (step 8 of the 9-step rule)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.repo_by_repo import CATALOG, analyze, integrate, NO_COPY_LICENSES


class AnalyzeTests(unittest.TestCase):
    def test_catalog_complete(self):
        self.assertEqual(len(CATALOG), 169)
        for slug, (repo, style, kit, lic) in CATALOG.items():
            self.assertTrue(repo and "/" in repo)
            self.assertIn(style, ("module", "house-kit", "catalog-ref", "pip-optional"))
            self.assertTrue(kit and lic)

    def test_analyze_all(self):
        for slug in CATALOG:
            info = analyze(slug)
            self.assertIsNotNone(info)
            self.assertEqual(info["slug"], slug)
            self.assertTrue(info["style"])

    def test_analyze_unknown(self):
        self.assertIsNone(analyze("nope-not-there"))

    def test_license_gating(self):
        for slug in CATALOG:
            info = analyze(slug)
            if info["license"] in NO_COPY_LICENSES:
                self.assertFalse(info["copy_ok"])
                self.assertEqual(info["style"], "catalog-ref")
            else:
                self.assertTrue(info["copy_ok"])


class IntegrateTests(unittest.TestCase):
    def test_integrate_one(self):
        r = integrate("langgraph")
        self.assertIn(r["status"], ("added", "upgraded"))
        self.assertTrue(r["detail"]["deep"])

    def test_integrate_unknown(self):
        r = integrate("definitely-not-a-repo")
        self.assertEqual(r["status"], "unknown-slug")


if __name__ == "__main__":
    unittest.main()
