"""Offline tests — batch 30 (OpenFDA #394, FHIR #387)."""
from __future__ import annotations

import json
import unittest

from brain import fhir_integration as fhir
from brain import openfda_integration as openfda

LABEL = {"meta": {"results": {"total": 1}}, "results": [{
    "id": "label-1",
    "openfda": {"brand_name": ["Aspirin"], "generic_name": ["aspirin"],
                "manufacturer_name": ["ACME"], "route": ["ORAL"],
                "product_type": ["HUMAN OTC DRUG"]},
    "indications_and_usage": ["Pain relief."],
    "warnings": ["Do not exceed dose."],
}]}

ADVERSE = {"results": [{
    "safetyreportid": "SR-1", "serious": 1,
    "patient": {"drug": [{"medicinalproduct": "Aspirin"}],
                "reaction": [{"reactionmeddrapt": "Headache"},
                             {"reactionmeddrapt": "Nausea"}]}},
    {"safetyreportid": "SR-2", "serious": 0,
     "patient": {"drug": [{"medicinalproduct": "Aspirin"}],
                 "reaction": [{"reactionmeddrapt": "Headache"}]}}]}

BUNDLE = {"resourceType": "Bundle", "type": "collection", "total": 2, "entry": [
    {"resource": {"resourceType": "Patient", "id": "p1"}},
    {"resource": {"resourceType": "Observation", "id": "o1"}},
]}

PATIENT = {"resourceType": "Patient", "id": "p1",
           "name": [{"family": "Khan", "given": ["Ali"]}], "birthDate": "2010-05-01",
           "gender": "male"}

OBS = {"resourceType": "Observation", "status": "final",
       "code": {"text": "Heart rate", "coding": [{"system": "http://loinc.org"}]},
       "valueQuantity": {"value": 72, "unit": "beats/min"},
       "effectiveDateTime": "2024-01-01T10:00:00Z"}


class OpenFdaTests(unittest.TestCase):
    def test_label(self) -> None:
        out = openfda.parse_label(LABEL)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["count"], 1)
        rec = out["labels"][0]
        self.assertEqual(rec["brand_name"], "Aspirin")
        self.assertEqual(rec["manufacturer"], "ACME")
        self.assertIn("ORAL", rec["routes"])
        self.assertGreater(rec["warnings_chars"], 0)

    def test_adverse(self) -> None:
        out = openfda.parse_adverse(ADVERSE)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["reports"], 2)
        self.assertEqual(out["serious"], 1)
        self.assertEqual(out["top_reactions"][0], {"reaction": "headache", "count": 2})

    def test_errors(self) -> None:
        self.assertFalse(openfda.parse_label("not json")["ok"])
        self.assertFalse(openfda.parse_label({"x": 1})["ok"])


class FhirTests(unittest.TestCase):
    def test_bundle(self) -> None:
        out = fhir.parse_bundle(json.dumps(BUNDLE))
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["entries"], 2)
        self.assertEqual(out["by_type"], {"Patient": 1, "Observation": 1})

    def test_patient(self) -> None:
        out = fhir.validate_patient(PATIENT)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["problems"], [])
        self.assertTrue(out["has_birthdate"])
        bad = fhir.validate_patient({"resourceType": "Patient", "id": "x",
                                     "name": [], "birthDate": "01-2010"})
        self.assertFalse(bad["ok"])
        self.assertTrue(any("name" in p for p in bad["problems"]))

    def test_observation(self) -> None:
        out = fhir.observation_summary(OBS)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["code"], "Heart rate")
        self.assertEqual(out["value"], 72)
        self.assertEqual(out["unit"], "beats/min")
        self.assertEqual(out["status"], "final")

    def test_errors(self) -> None:
        self.assertFalse(fhir.parse_bundle({"resourceType": "Patient"})["ok"])
        self.assertFalse(fhir.validate_patient({"resourceType": "Observation"})["ok"])
        self.assertFalse(fhir.observation_summary({"resourceType": "Patient"})["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertEqual(openfda.info()["license"], "CC0-1.0")
        self.assertIn("NOASSERTION", fhir.info()["license"])


if __name__ == "__main__":
    unittest.main()
