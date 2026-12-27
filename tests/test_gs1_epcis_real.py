"""Real GS1 EPCIS 2.0 integration tests (offline — no network calls).

Covers:
* metadata
* epcpy GS1 identifier parsing (SGTIN → GS1 key + scheme)
* EPCIS 2.0 event validation (valid/invalid)
* event builder round-trip through validator + document build
"""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import gs1_epcis_integration as ep  # noqa: E402


class InfoTests(unittest.TestCase):
    def test_metadata(self):
        info = ep.gs1_epcis_get_info()
        self.assertTrue(info["available"])
        self.assertTrue(info["epcpy_available"])
        self.assertIn("ObjectEvent", info["event_types"])
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(ep, cap, None)), cap)


class IdentifierTests(unittest.TestCase):
    def test_parse_sgtin(self):
        out = ep.gs1_parse_epc("urn:epc:id:sgtin:0614141.107346.2017")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["gs1_key"], "10614141073464")

    def test_scheme(self):
        out = ep.gs1_epc_scheme("urn:epc:id:sgtin:0614141.107346.2017")
        self.assertTrue(out["ok"], out)
        self.assertTrue(out["scheme"])

    def test_bad_uri(self):
        self.assertFalse(ep.gs1_parse_epc("not-an-epc")["ok"])
        self.assertIn("required", ep.gs1_parse_epc("")["error"])


class ValidationTests(unittest.TestCase):
    def test_valid_object_event(self):
        event = {"type": "ObjectEvent", "eventTime": "2026-12-19T10:00:00Z",
                 "recordTime": "2026-12-19T10:00:01Z",
                 "eventID": "urn:uuid:1234", "action": "OBSERVE",
                 "epcList": ["urn:epc:id:sgtin:0614141.107346.2017"]}
        out = ep.epcis2_validate_event(event)
        self.assertTrue(out["valid"], out)

    def test_missing_fields_invalid(self):
        out = ep.epcis2_validate_event({"type": "ObjectEvent"})
        self.assertFalse(out["valid"])
        self.assertTrue(out["errors"])

    def test_aggregation_requires_parent(self):
        out = ep.epcis2_validate_event({"type": "AggregationEvent",
                                        "eventTime": "2026-12-19T10:00:00Z",
                                        "eventID": "urn:x", "action": "ADD"})
        self.assertFalse(out["valid"])

    def test_unknown_type(self):
        out = ep.epcis2_validate_event({"type": "WeirdEvent",
                                        "eventTime": "2026-12-19T10:00:00Z"})
        self.assertFalse(out["valid"])

    def test_document_validation(self):
        built = ep.epcis2_build_event("ObjectEvent", "OBSERVE",
                                      epc_list=["urn:epc:id:sgtin:0614141.107346.2017"])
        self.assertTrue(built["ok"], built)
        doc = ep.epcis2_build_document([built["event"]])
        self.assertTrue(doc["ok"], doc)
        out = ep.epcis2_validate_document(doc["document"])
        self.assertTrue(out["valid"], out)
        self.assertEqual(out["event_count"], 1)

    def test_bad_action_rejected(self):
        out = ep.epcis2_build_event("ObjectEvent", "FLY")
        self.assertFalse(out["ok"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
