"""Real pydicom integration tests (offline — generated DICOM file)."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import pydicom_integration as pdm  # noqa: E402


def _make_dicom(directory: str) -> str:
    import pydicom  # type: ignore
    from pydicom.dataset import FileDataset, FileMetaDataset  # type: ignore
    from pydicom.uid import CTImageStorage, ExplicitVRLittleEndian, generate_uid  # type: ignore

    path = os.path.join(directory, "sample.dcm")
    meta = FileMetaDataset()
    meta.MediaStorageSOPClassUID = CTImageStorage
    meta.MediaStorageSOPInstanceUID = generate_uid()
    meta.TransferSyntaxUID = ExplicitVRLittleEndian
    ds = FileDataset(path, {}, file_meta=meta, preamble=b"\0" * 128)
    ds.SOPClassUID = CTImageStorage
    ds.SOPInstanceUID = meta.MediaStorageSOPInstanceUID
    ds.StudyInstanceUID = generate_uid()
    ds.SeriesInstanceUID = generate_uid()
    ds.PatientName = "Khan^Ali"
    ds.PatientID = "12345"
    ds.Modality = "CT"
    ds.StudyDate = "20261220"
    ds.SeriesDescription = "Chest CT"
    ds.Rows = 2
    ds.Columns = 2
    ds.save_as(path, enforce_file_format=True)
    return path


class InfoTests(unittest.TestCase):
    def test_metadata(self):
        info = pdm.pydicom_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(info["license"], "MIT")
        self.assertEqual(info["package"], "pydicom")
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(pdm, cap, None)), cap)


class DicomTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = _make_dicom(self.tmp.name)

    def test_read_metadata(self):
        out = pdm.dicom_read_metadata(self.path)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["patient_name"], "Khan^Ali")
        self.assertEqual(out["patient_id"], "12345")
        self.assertEqual(out["modality"], "CT")
        self.assertEqual(out["rows"], 2)
        self.assertEqual(out["columns"], 2)
        self.assertTrue(out["sop_instance_uid"])

    def test_list_tags(self):
        out = pdm.dicom_list_tags(self.path, limit=100)
        self.assertTrue(out["ok"], out)
        self.assertGreater(out["count"], 5)
        keywords = [t["keyword"] for t in out["tags"]]
        self.assertIn("PatientName", keywords)

    def test_validate(self):
        out = pdm.dicom_validate(self.path)
        self.assertTrue(out["ok"], out)
        self.assertTrue(out["valid"], out)

    def test_anonymize(self):
        out_path = os.path.join(self.tmp.name, "anon.dcm")
        out = pdm.dicom_anonymize(self.path, out_path)
        self.assertTrue(out["ok"], out)
        self.assertTrue(os.path.isfile(out_path))
        meta = pdm.dicom_read_metadata(out_path)
        self.assertEqual(meta["patient_name"], "")
        self.assertEqual(meta["patient_id"], "")
        self.assertNotEqual(meta["sop_instance_uid"],
                            pdm.dicom_read_metadata(self.path)["sop_instance_uid"])
        # no overwrite without flag
        again = pdm.dicom_anonymize(self.path, out_path)
        self.assertFalse(again["ok"])
        self.assertIn("exists", again["error"])

    def test_guards(self):
        self.assertIn("required", pdm.dicom_read_metadata("")["error"])
        self.assertIn("not found", pdm.dicom_read_metadata(os.path.join(self.tmp.name, "x.dcm"))["error"])
        bad = os.path.join(self.tmp.name, "bad.dcm")
        with open(bad, "w", encoding="utf-8") as fh:
            fh.write("not a dicom")
        self.assertFalse(pdm.dicom_read_metadata(bad)["ok"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
