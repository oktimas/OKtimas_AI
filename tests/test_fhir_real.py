"""Real FHIR integration tests (offline — no network calls)."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import fhir_integration as fh  # noqa: E402

_ENV_KEYS = ("FHIR_BASE_URL", "FHIR_ACCESS_TOKEN", "FHIR_ENV",
             "FHIR_ALLOW_LIVE", "FHIR_ALLOW_WRITE")

_PATIENT = {"resourceType": "Patient", "id": "p1",
            "name": [{"family": "Khan", "given": ["Ali"]}]}


class _EnvMixin(unittest.TestCase):
    def setUp(self):
        self._saved = {key: os.environ.get(key) for key in _ENV_KEYS}
        for key in _ENV_KEYS:
            os.environ.pop(key, None)

    def tearDown(self):
        for key, value in self._saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


class InfoTests(unittest.TestCase):
    def test_metadata(self):
        info = fh.fhir_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(info["package"], "fhir.resources")
        self.assertEqual(info["default_env"], "sandbox")
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(fh, cap, None)), cap)


class ValidationTests(unittest.TestCase):
    def test_valid_patient(self):
        out = fh.fhir_validate_resource(_PATIENT)
        self.assertTrue(out["ok"], out)
        self.assertTrue(out["valid"], out)
        self.assertEqual(out["normalised"]["name"][0]["family"], "Khan")

    def test_valid_observation(self):
        obs = {"resourceType": "Observation", "status": "final",
               "code": {"text": "heart rate"}}
        out = fh.fhir_validate_resource(obs)
        self.assertTrue(out["ok"], out)
        self.assertTrue(out["valid"], out)

    def test_invalid_patient(self):
        bad = {"resourceType": "Patient", "id": "p1", "birthDate": "not-a-date"}
        out = fh.fhir_validate_resource(bad)
        self.assertTrue(out["ok"], out)
        self.assertFalse(out["valid"])

    def test_missing_type_and_unknown(self):
        self.assertFalse(fh.fhir_validate_resource({"id": "x"})["valid"])
        out = fh.fhir_validate_resource({"resourceType": "NotAResource"})
        self.assertFalse(out["ok"])


class ClientTests(_EnvMixin):
    def test_missing_base(self):
        out = fh.fhir_get_metadata()
        self.assertFalse(out["ok"])
        self.assertIn("FHIR_BASE_URL", out["error"])

    def test_build_request(self):
        os.environ["FHIR_BASE_URL"] = "https://fhir.example/r4"
        os.environ["FHIR_ACCESS_TOKEN"] = "tok"
        built = fh.fhir_build_request("GET", "/Patient", params={"family": "Khan", "_count": 5})
        self.assertTrue(built["ok"], built)
        self.assertEqual(built["url"], "https://fhir.example/r4/Patient?family=Khan&_count=5")
        self.assertEqual(built["headers"]["Authorization"], "Bearer tok")
        self.assertEqual(built["headers"]["Accept"], "application/fhir+json")

    def test_production_gate(self):
        os.environ["FHIR_BASE_URL"] = "https://fhir.example/r4"
        os.environ["FHIR_ENV"] = "production"
        out = fh.fhir_build_request("GET", "/metadata")
        self.assertFalse(out["ok"])
        self.assertIn("Tier 3", out["error"])
        os.environ["FHIR_ALLOW_LIVE"] = "1"
        self.assertTrue(fh.fhir_build_request("GET", "/metadata")["ok"])

    def test_write_gate(self):
        os.environ["FHIR_BASE_URL"] = "https://fhir.example/r4"
        out = fh.fhir_create(_PATIENT)
        self.assertFalse(out["ok"])
        self.assertIn("FHIR_ALLOW_WRITE", out["error"])

    def test_input_guards(self):
        self.assertIn("resource_type", fh.fhir_search("")["error"])
        self.assertIn("required", fh.fhir_read("Patient", "")["error"])
        self.assertIn("resourceType", fh.fhir_create({"id": "x"})["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
