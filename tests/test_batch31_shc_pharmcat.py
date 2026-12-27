"""Offline tests — batch 31 (SMART Health Cards #388, PharmCAT #395)."""
from __future__ import annotations

import base64
import json
import unittest
import zlib

from brain import healthcards_integration as shc
from brain import pharmcat_integration as pharmcat


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _make_shc(deflate: bool = True) -> str:
    header = {"alg": "ES256", "zip": "DEF", "kid": "test-key-1"} if deflate else {"alg": "ES256"}
    bundle = {"resourceType": "Bundle", "type": "collection", "entry": [
        {"resource": {"resourceType": "Patient", "id": "p1"}},
        {"resource": {"resourceType": "Immunization", "id": "i1"}},
        {"resource": {"resourceType": "Immunization", "id": "i2"}},
    ]}
    raw = json.dumps(bundle).encode("utf-8")
    if deflate:
        comp = zlib.compressobj(9, zlib.DEFLATED, -15)
        raw = comp.compress(raw) + comp.flush()
    return f"{_b64(json.dumps(header).encode())}.{_b64(raw)}.{_b64(b'sig')}"


VCF = """##fileformat=VCFv4.2
#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSAMPLE1
1\t1000\trs12345\tA\tG\t50\tPASS\t.\tGT\t0/1
1\t2000\trs67890\tC\tT\t60\tPASS\t.\tGT\t1/1
10\t3000\t.\tG\tA\t.\tPASS\t.\tGT\t0/0
"""

REPORT = {"genes": {
    "CYP2C19": {"call": {"phenotype": "Normal Metabolizer",
                          "diplotypes": ["*1/*1"],
                          "recommendation": "Use label recommended dosing"}},
    "CYP2D6": {"call": {"phenotype": "Intermediate Metabolizer"}},
}, "drugs": {"clopidogrel": {}, "codeine": {}}}


class HealthCardsTests(unittest.TestCase):
    def test_decode_deflated(self) -> None:
        out = shc.decode_shc(_make_shc(True))
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["algo"], "ES256")
        self.assertEqual(out["zip"], "DEF")
        self.assertEqual(out["kid"], "test-key-1")
        self.assertEqual(out["bundle_type"], "Bundle")
        self.assertEqual(out["entries"], 3)
        self.assertEqual(out["by_type"], {"Patient": 1, "Immunization": 2})
        self.assertFalse(out["verified"])  # honest: signature not checked
        self.assertIn("NOT checked", out["note"])

    def test_decode_plain(self) -> None:
        out = shc.decode_shc(_make_shc(False))
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["entries"], 3)
        self.assertEqual(out["zip"], "")

    def test_qr_path(self) -> None:
        jws = _make_shc(True)
        digits = "".join(f"{ord(ch) - 45:02d}" for ch in jws)
        qr = "shc:/" + digits
        out = shc.decode_shc(qr)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["entries"], 3)
        direct = shc.decode_shc_qr(qr)
        self.assertEqual(direct["jws"], jws)

    def test_errors(self) -> None:
        self.assertFalse(shc.decode_shc("not-a-jws")["ok"])
        self.assertFalse(shc.decode_shc("a.b.c")["ok"])
        self.assertFalse(shc.decode_shc_qr("nope")["ok"])


class PharmCatTests(unittest.TestCase):
    def test_vcf(self) -> None:
        out = pharmcat.parse_vcf(VCF)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["sample_count"], 1)
        self.assertEqual(out["samples"], ["SAMPLE1"])
        self.assertEqual(out["variants"], 3)
        self.assertEqual(out["rsids"], 2)
        first = out["first_variants"][0]
        self.assertEqual(first["id"], "rs12345")
        self.assertEqual(first["genotypes"], [{"sample": "SAMPLE1", "gt": "0/1"}])

    def test_vcf_errors(self) -> None:
        self.assertFalse(pharmcat.parse_vcf("random text")["ok"])
        self.assertFalse(pharmcat.parse_vcf(None)["ok"])

    def test_report(self) -> None:
        out = pharmcat.summarize_report(REPORT)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["genes"], 2)
        self.assertEqual(out["drugs"], 2)
        cyp = {row["gene"]: row for row in out["gene_rows"]}
        self.assertEqual(cyp["CYP2C19"]["phenotype"], "Normal Metabolizer")
        self.assertEqual(cyp["CYP2C19"]["diplotype"], "*1/*1")
        self.assertIn("codeine", out["drug_names"])

    def test_report_errors(self) -> None:
        self.assertFalse(pharmcat.summarize_report("no json")["ok"])
        self.assertFalse(pharmcat.summarize_report(42)["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertIn("NOASSERTION", shc.info()["license"])
        self.assertEqual(pharmcat.info()["license"], "MPL-2.0")


if __name__ == "__main__":
    unittest.main()
