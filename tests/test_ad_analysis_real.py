"""Real AD export analysis tests (offline — BloodHound/SharpHound JSON)."""

from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import ad_analysis_integration as ad  # noqa: E402

_SAMPLE = [
    {"ObjectType": "User", "ObjectIdentifier": "S-1-5-21-1",
     "Properties": {"name": "SVC_SQL@CORP.LOCAL", "samaccountname": "svc_sql",
                    "enabled": True, "hasspn": True, "dontreqpreauth": False,
                    "unconstraineddelegation": False, "admincount": False}},
    {"ObjectType": "User", "ObjectIdentifier": "S-1-5-21-2",
     "Properties": {"name": "JDOE@CORP.LOCAL", "samaccountname": "jdoe",
                    "enabled": True, "hasspn": False, "dontreqpreauth": True,
                    "unconstraineddelegation": False, "admincount": False}},
    {"ObjectType": "Computer", "ObjectIdentifier": "S-1-5-21-3",
     "Properties": {"name": "DC01.CORP.LOCAL", "enabled": True,
                    "unconstraineddelegation": True, "admincount": True}},
]


class InfoTests(unittest.TestCase):
    def test_metadata(self):
        info = ad.bloodhound_get_info()
        self.assertTrue(info["available"])
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(ad, cap, None)), cap)


class AnalysisTests(unittest.TestCase):
    def test_summarize(self):
        out = ad.bloodhound_summarize(_SAMPLE)
        self.assertEqual(out["total"], 3)
        self.assertEqual(out["counts"], {"User": 2, "Computer": 1})

    def test_kerberoastable(self):
        out = ad.bloodhound_find_kerberoastable(_SAMPLE)
        self.assertEqual(out["count"], 1)
        self.assertEqual(out["findings"][0]["samaccountname"], "svc_sql")

    def test_asrep(self):
        out = ad.bloodhound_find_asrep_roastable(_SAMPLE)
        self.assertEqual(out["count"], 1)
        self.assertEqual(out["findings"][0]["samaccountname"], "jdoe")

    def test_unconstrained(self):
        out = ad.bloodhound_find_unconstrained_delegation(_SAMPLE)
        self.assertEqual(out["count"], 1)
        self.assertEqual(out["findings"][0]["name"], "DC01.CORP.LOCAL")

    def test_privileged(self):
        out = ad.bloodhound_find_privileged(_SAMPLE)
        self.assertEqual(out["count"], 1)

    def test_analyze_export_dict_and_json(self):
        out = ad.bloodhound_analyze_export(_SAMPLE)
        self.assertTrue(out["ok"])
        self.assertEqual(out["summary"]["User"], 2)
        out2 = ad.bloodhound_analyze_export(json.dumps(_SAMPLE))
        self.assertTrue(out2["ok"])
        out3 = ad.bloodhound_analyze_export({"data": _SAMPLE})
        self.assertEqual(out3["summary"]["Computer"], 1)

    def test_analyze_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "users.json"), "w", encoding="utf-8") as fh:
                json.dump(_SAMPLE[:2], fh)
            with open(os.path.join(tmp, "computers.json"), "w", encoding="utf-8") as fh:
                json.dump(_SAMPLE[2:], fh)
            out = ad.bloodhound_analyze_directory(tmp)
            self.assertTrue(out["ok"], out)
            self.assertEqual(out["summary"]["User"], 2)
            self.assertEqual(out["summary"]["Computer"], 1)
            self.assertEqual(sorted(out["files"]), ["computers.json", "users.json"])

    def test_bad_inputs(self):
        self.assertFalse(ad.bloodhound_analyze_directory("Z:/nope")["ok"])
        self.assertFalse(ad.bloodhound_analyze_export("{not json")["ok"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
