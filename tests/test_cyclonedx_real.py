"""Real CycloneDX integration tests (offline — no network calls)."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import cyclonedx_integration as cdx  # noqa: E402


class InfoTests(unittest.TestCase):
    def test_metadata(self):
        info = cdx.cyclonedx_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertEqual(info["package"], "cyclonedx-python-lib")
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(cdx, cap, None)), cap)

    def test_schema_versions(self):
        out = cdx.cyclonedx_schema_versions()
        self.assertTrue(out["ok"])
        self.assertTrue(out["versions"])


class BuildTests(unittest.TestCase):
    def test_build_and_validate_json(self):
        out = cdx.cyclonedx_build_sbom(
            [{"name": "requests", "version": "2.32.0"},
             {"name": "openai", "version": "1.0.0", "type": "library"}],
            name="oktimas-test", version="0.1", schema_version="V1_6", fmt="json")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["format"], "JSON")
        self.assertEqual(out["component_count"], 2)
        self.assertIn("bomFormat", out["sbom"])
        self.assertIn("requests", out["sbom"])

        checked = cdx.cyclonedx_validate(out["sbom"], "json", "V1_6")
        self.assertTrue(checked["ok"], checked)
        self.assertTrue(checked["valid"], checked)

    def test_build_and_validate_xml(self):
        out = cdx.cyclonedx_build_sbom([{"name": "sample-pkg", "version": "1.2.3"}],
                                       fmt="xml", schema_version="V1_5")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["format"], "XML")
        checked = cdx.cyclonedx_validate(out["sbom"], "xml", "V1_5")
        self.assertTrue(checked["ok"], checked)
        self.assertTrue(checked["valid"], checked)

    def test_validate_garbage(self):
        out = cdx.cyclonedx_validate('{"not": "an sbom"}', "json")
        self.assertTrue(out["ok"], out)
        self.assertFalse(out["valid"])

    def test_empty_guard(self):
        self.assertFalse(cdx.cyclonedx_validate("")["ok"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
