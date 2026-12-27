"""Real health/clinical/DICOM integration tests (offline — no network calls)."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import health_apis_integration as hp  # noqa: E402

_ENV_KEYS = ("HEALTH_ENV", "HEALTH_ALLOW_LIVE", "HEALTH_ALLOW_WRITE", "HEALTH_ALLOW_NETWORK",
             "GNUHEALTH_URL", "GNUHEALTH_TOKEN", "HOSPITALRUN_URL", "HOSPITALRUN_TOKEN",
             "OPENMRS_URL", "OPENMRS_USERNAME", "OPENMRS_PASSWORD",
             "VISTA_URL", "VISTA_TOKEN", "OPENCELL_URL",
             "ORTHANC_URL", "ORTHANC_USER", "ORTHANC_PASSWORD",
             "MIRTH_URL", "MIRTH_USERNAME", "MIRTH_PASSWORD",
             "SNOWSTORM_URL", "UMLS_API_KEY", "RXNORM_URL", "LOINC_URL",
             "OPENFDA_URL", "CLINICALTRIALS_URL", "HAPI_HL7V2_URL")

_HL7 = ("MSH|^~\\&|OKTIMAS|HOSP|LAB|HOSP|202612231200||ADT^A01|MSG00001|P|2.5\r"
        "PID|1||123456^^^HOSP^MR||Khan^Ali||19800101|M\r"
        "OBX|1|NM|8867-4^Heart rate^LN||72|/min|||||F")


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
        info = hp.health_apis_get_info()
        self.assertTrue(info["available"])
        self.assertTrue(info["pynetdicom_available"])
        self.assertTrue(info["simpleitk_available"])
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(hp, cap, None)), cap)


class Hl7Tests(unittest.TestCase):
    def test_parse_message(self):
        out = hp.hl7v2_parse(_HL7)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["message_type"], "ADT^A01")
        self.assertEqual(out["control_id"], "MSG00001")
        self.assertEqual(out["segment_names"], ["MSH", "PID", "OBX"])
        self.assertEqual(out["patient"]["patient_id"], "123456")
        self.assertEqual(out["patient"]["sex"], "M")
        self.assertIn("Khan", out["patient"]["patient_name"])
        self.assertEqual(out["observations"][0]["value"], "72")

    def test_invalid_message(self):
        self.assertFalse(hp.hl7v2_parse("")["ok"])
        self.assertFalse(hp.hl7v2_parse("PID|1||123")["ok"])


class SimpleItkTests(unittest.TestCase):
    def test_image_info(self):
        import SimpleITK as sitk  # type: ignore
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "sample.mha")
            img = sitk.Image(4, 5, sitk.sitkUInt8)
            img.SetSpacing((0.5, 0.25))
            img.SetOrigin((1.0, 2.0))
            img += 7
            sitk.WriteImage(img, path)
            out = hp.sitk_image_info(path)
            self.assertTrue(out["ok"], out)
            self.assertEqual(out["dimension"], 2)
            self.assertEqual(out["size"], [4, 5])
            self.assertEqual(out["spacing"], [0.5, 0.25])
            self.assertEqual(out["min"], 7.0)
            self.assertEqual(out["max"], 7.0)

    def test_guards(self):
        self.assertIn("required", hp.sitk_image_info("")["error"])
        self.assertIn("not found", hp.sitk_image_info("Z:/nope.dcm")["error"])


class BuilderTests(_EnvMixin):
    def test_orthanc_builder(self):
        os.environ["ORTHANC_URL"] = "http://orthanc.example:8042"
        os.environ["ORTHANC_PASSWORD"] = "pw"
        built = hp.orthanc_build_request("/patients", {"limit": 5})
        self.assertTrue(built["ok"], built)
        self.assertEqual(built["url"], "http://orthanc.example:8042/patients?limit=5")
        self.assertEqual(built["auth"], ("orthanc", "pw"))

    def test_mirth_builder(self):
        os.environ["MIRTH_URL"] = "https://mirth.example:8443"
        os.environ["MIRTH_USERNAME"] = "admin"
        os.environ["MIRTH_PASSWORD"] = "pw"
        built = hp.mirth_build_request("/api/channels")
        self.assertEqual(built["url"], "https://mirth.example:8443/api/channels")
        self.assertEqual(built["auth"], ("admin", "pw"))
        self.assertEqual(built["headers"]["X-Requested-With"], "OKTIMAS")

    def test_openmrs_builder(self):
        os.environ["OPENMRS_URL"] = "https://bahmni.example"
        os.environ["OPENMRS_USERNAME"] = "superman"
        os.environ["OPENMRS_PASSWORD"] = "pw"
        built = hp.bahmni_build_request("/openmrs/ws/rest/v1/patient", {"q": "ali"})
        self.assertEqual(built["url"], "https://bahmni.example/openmrs/ws/rest/v1/patient?q=ali")
        self.assertEqual(built["auth"], ("superman", "pw"))

    def test_snowstorm_builder(self):
        os.environ["SNOWSTORM_URL"] = "https://snow.example"
        built = hp.snowstorm_build_request("/browser/MAIN/concepts", {"term": "fever"})
        self.assertTrue(built["ok"], built)
        self.assertEqual(built["url"], "https://snow.example/browser/MAIN/concepts?term=fever")

    def test_platform_builders(self):
        os.environ["GNUHEALTH_URL"] = "https://gh.example"
        os.environ["GNUHEALTH_TOKEN"] = "t"
        g = hp.gnuhealth_build_request("/api/v2/patient")
        self.assertEqual(g["url"], "https://gh.example/api/v2/patient")
        self.assertEqual(g["headers"]["Authorization"], "Bearer t")
        os.environ["HOSPITALRUN_URL"] = "https://hr.example"
        h = hp.hospitalrun_build_request("/api/patients")
        self.assertEqual(h["url"], "https://hr.example/api/patients")
        os.environ["VISTA_URL"] = "https://vista.example"
        v = hp.vista_build_request("/rpc")
        self.assertEqual(v["url"], "https://vista.example/rpc")


class CdsHooksTests(_EnvMixin):
    def test_discovery_requires_base(self):
        self.assertIn("base_url", hp.cds_hooks_discovery("")["error"])

    def test_invoke_guards(self):
        self.assertIn("required", hp.cds_hooks_invoke("", "", "")["error"])
        os.environ["HEALTH_ENV"] = "sandbox"
        self.assertIn("HEALTH_ALLOW_WRITE", hp.cds_hooks_invoke("https://fhir.example", "svc", "patient-view")["error"])


class GuardTests(_EnvMixin):
    def test_network_gate_for_dicom_echo(self):
        out = hp.dicom_echo("dicom.example", 11112)
        self.assertFalse(out["ok"])
        self.assertTrue(out.get("network"))
        self.assertIn("HEALTH_ALLOW_NETWORK", out["error"])
        self.assertIn("host", hp.dicom_echo("")["error"])

    def test_missing_credentials(self):
        self.assertIn("missing credentials", hp.orthanc_system()["error"])
        self.assertIn("missing credentials", hp.mirth_list_channels()["error"])
        self.assertIn("missing credentials", hp.openmrs_list_patients()["error"])
        self.assertIn("UMLS_API_KEY", hp.umls_search("diabetes")["error"])

    def test_production_gate(self):
        os.environ["HEALTH_ENV"] = "production"
        out = hp.snowstorm_build_request("/browser/MAIN/concepts", {"term": "x"})
        self.assertFalse(out["ok"])
        self.assertIn("Tier 3", out["error"])
        os.environ["HEALTH_ALLOW_LIVE"] = "1"
        self.assertTrue(hp.snowstorm_build_request("/browser/MAIN/concepts", {"term": "x"})["ok"])

    def test_input_guards(self):
        self.assertIn("term", hp.snowstorm_search("")["error"])
        self.assertIn("concept_id", hp.snowstorm_get_concept("")["error"])
        self.assertIn("name", hp.rxnorm_drugs("")["error"])
        self.assertIn("terms", hp.loinc_search("")["error"])
        self.assertIn("term", hp.clinicaltrials_search("")["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
