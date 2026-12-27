# -*- coding: utf-8 -*-
"""Planka (#171) + 600-row matrix tools — offline tests.

Planka ka licence OSI nahi hai (PLANKA Community / Fair Use), is liye test ye bhi
pin karta hai ke adapter wo baat saaf batata hai. Matrix tools generated JSON
padhte hain; file na ho to wo bhi honest error dete hain.
"""
from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import repo14_171_planka as planka  # noqa: E402
from brain import repo14_services as services  # noqa: E402
from brain import repo_client_engine as engine  # noqa: E402


class PlankaTests(unittest.TestCase):
    def test_api_key_goes_into_x_api_key_header(self):
        out = engine.build_request(planka.SERVICE, "projects", token="plk-key")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["request"]["headers"]["X-Api-Key"], "plk-key")
        self.assertTrue(out["request"]["url"].startswith(
            "http://localhost:3000/api"), out["request"]["url"])

    def test_missing_key_is_refused(self):
        out = engine.build_request(planka.SERVICE, "projects")
        self.assertFalse(out["ok"])
        self.assertIn("api key required", out["error"])

    def test_path_parameter_substitution(self):
        out = engine.build_request(planka.SERVICE, "project",
                                   params={"id": "abc123"}, token="k")
        self.assertTrue(out["ok"], out)
        self.assertTrue(out["request"]["url"].endswith("/api/projects/abc123"),
                        out["request"]["url"])

    def test_routes_came_from_the_clone(self):
        # evidence: server/config/routes.js se extract hue
        self.assertIn("bootstrap", planka.SERVICE["endpoints"])
        self.assertEqual(planka.SERVICE["endpoints"]["bootstrap"]["path"],
                         "/bootstrap")
        self.assertIn("routes.js", planka.EVIDENCE)

    def test_writes_are_flagged(self):
        plan = planka.plan()
        self.assertIn("create_project", plan["writes"])
        self.assertIn("delete_project", plan["writes"])
        self.assertIn("projects", plan["reads"])
        self.assertNotIn("projects", plan["writes"])

    def test_licence_is_stated_as_non_osi(self):
        info = planka.info()
        self.assertIn("PLANKA", info["license"])
        self.assertIn("non-OSI", info["license"])
        self.assertIn("commercial hosting", info["licence_verdict"])
        self.assertFalse(info["upstream_code_copied"])

    def test_call_needs_approval(self):
        with self.assertRaises(PermissionError):
            planka.call("projects")


class MatrixToolTests(unittest.TestCase):
    def test_summary_shape_or_honest_missing(self):
        out = services.matrix_summary()
        if not out.get("ok"):
            self.assertIn("error", out)
            return
        self.assertGreater(out["rows"], 0)
        self.assertIn("classes", out)
        self.assertIn("licences", out)
        self.assertIsInstance(out["deep_adapters"], int)

    def test_row_lookup(self):
        out = services.matrix_row(number=1)
        if not out.get("ok") and "not in matrix" in str(out.get("error")):
            self.skipTest("matrix not generated yet")
        if not out.get("ok"):
            self.assertIn("error", out)
            return
        row = out["row"]
        self.assertEqual(row["num"], 1)
        self.assertIn("license", row)
        self.assertIn("class", row)

    def test_registry_exposes_matrix_tools(self):
        tools = services.tools()
        self.assertIn("repo14_matrix_summary", tools)
        self.assertIn("repo14_matrix_row", tools)
        self.assertIn("planka_api_call", tools)


if __name__ == "__main__":
    unittest.main()
