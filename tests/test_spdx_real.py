"""Real SPDX integration tests (offline — no network calls)."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import spdx_integration as spdx  # noqa: E402

_VALID_DOC = """SPDXVersion: SPDX-2.3
DataLicense: CC0-1.0
SPDXID: SPDXRef-DOCUMENT
DocumentName: oktimas-test
DocumentNamespace: https://example.com/spdx/oktimas-test
Creator: Tool: oktimas-1.0
Created: 2026-12-19T00:00:00Z

PackageName: oktimas-sbom
SPDXID: SPDXRef-Package-oktimas
PackageVersion: 1.0.0
PackageDownloadLocation: NOASSERTION
FilesAnalyzed: false
PackageLicenseConcluded: NOASSERTION
PackageLicenseDeclared: NOASSERTION
PackageCopyrightText: NOASSERTION

Relationship: SPDXRef-DOCUMENT DESCRIBES SPDXRef-Package-oktimas
"""


class InfoTests(unittest.TestCase):
    def test_metadata(self):
        info = spdx.spdx_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(info["package"], "spdx-tools")
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(spdx, cap, None)), cap)


class ValidateTests(unittest.TestCase):
    def test_valid_document(self):
        out = spdx.spdx_validate_document_text(_VALID_DOC)
        self.assertTrue(out["ok"], out)
        self.assertTrue(out["valid"], out)
        self.assertEqual(out["package_count"], 1)

    def test_invalid_document(self):
        out = spdx.spdx_validate_document_text("SPDXVersion: SPDX-2.3\nDocumentName: x\n")
        self.assertTrue(out["ok"], out)
        self.assertFalse(out["valid"])
        self.assertTrue(out["messages"])

    def test_empty_and_missing(self):
        self.assertFalse(spdx.spdx_validate_document_text("")["ok"])
        self.assertIn("required", spdx.spdx_validate_file("")["error"])
        self.assertIn("not found", spdx.spdx_validate_file("Z:/nope/missing.spdx")["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
