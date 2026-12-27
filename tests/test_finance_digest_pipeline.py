"""Flagship pipeline tests: emails -> Excel + PDF -> WhatsApp draft (offline)."""
import json
import os
import shutil
import tempfile
import unittest
from unittest import mock


class FinanceDigestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._env = os.environ.get("OKTIMAS_FINANCE_DIGEST_DIR")
        cls.tmp = tempfile.mkdtemp(prefix="fd_test_")
        os.environ["OKTIMAS_FINANCE_DIGEST_DIR"] = cls.tmp

    @classmethod
    def tearDownClass(cls):
        if cls._env is None:
            os.environ.pop("OKTIMAS_FINANCE_DIGEST_DIR", None)
        else:
            os.environ["OKTIMAS_FINANCE_DIGEST_DIR"] = cls._env
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def setUp(self):
        from brain.finance_digest_pipeline import SAMPLE_EMAILS
        self.sample = SAMPLE_EMAILS
        self.out = tempfile.mkdtemp(dir=self.tmp)

    def test_sample_run_end_to_end(self):
        from brain.finance_digest_pipeline import run_pipeline
        m = run_pipeline(self.sample, out_dir=self.out, threshold=100)
        self.assertTrue(m["ok"])
        self.assertTrue(m["dry_run"])
        self.assertFalse(m["sent"])
        self.assertEqual(m["counts"]["emails"], 5)
        self.assertEqual(m["counts"]["financial_added"], 4)
        self.assertIn("threshold", m["alert"])
        kinds = {f["kind"] for f in m["files"]}
        self.assertEqual(kinds, {"xlsx", "pdf"})
        for f in m["files"]:
            self.assertTrue(os.path.isfile(f["path"]))
            self.assertGreater(f["bytes"], 500)
        with open(m["files"][0]["path"], "rb") as fh:
            self.assertEqual(fh.read(2), b"PK")
        with open(m["files"][1]["path"], "rb") as fh:
            self.assertEqual(fh.read(4), b"%PDF")
        self.assertTrue(os.path.isfile(os.path.join(self.out, "manifest.json")))
        self.assertIn("Finance digest", m["draft"])
        self.assertIn("1,250.00", m["draft"])

    def test_manifest_json_roundtrip(self):
        from brain.finance_digest_pipeline import run_pipeline
        m = run_pipeline(self.sample, out_dir=self.out)
        with open(os.path.join(self.out, "manifest.json"), encoding="utf-8") as f:
            on_disk = json.load(f)
        self.assertEqual(on_disk["out_dir"], m["out_dir"])
        self.assertTrue(on_disk["ok"])

    def test_no_emails_rejected(self):
        from brain.finance_digest_pipeline import run_pipeline
        self.assertFalse(run_pipeline([])["ok"])

    def test_no_persist_by_default(self):
        from brain.finance_digest_pipeline import run_pipeline
        from brain.skill_packs import email_intel
        with mock.patch.object(email_intel, "save_finance") as save:
            run_pipeline(self.sample, out_dir=self.out)
        save.assert_not_called()

    def test_persist_opt_in(self):
        from brain.finance_digest_pipeline import run_pipeline
        from brain.skill_packs import email_intel
        with mock.patch.object(email_intel, "save_finance", return_value="x") as save:
            m = run_pipeline(self.sample, out_dir=self.out, persist=True)
        save.assert_called_once()
        self.assertTrue(m["persisted"])
        self.assertFalse(m["dry_run"])

    def test_no_draft_saved_by_default(self):
        from brain.finance_digest_pipeline import run_pipeline
        from brain import whatsapp_layer as wa
        with mock.patch.object(wa, "save_drafts") as save:
            run_pipeline(self.sample, out_dir=self.out)
        save.assert_not_called()

    def test_save_draft_opt_in_never_sends(self):
        from brain.finance_digest_pipeline import run_pipeline
        from brain import whatsapp_layer as wa
        with mock.patch.object(wa, "load_drafts", return_value=[]), \
                mock.patch.object(wa, "save_drafts") as save:
            m = run_pipeline(self.sample, out_dir=self.out, save_draft=True)
        save.assert_called_once()
        self.assertTrue(m["saved_draft"])
        self.assertFalse(m["sent"])
        drafts = save.call_args[0][0]
        self.assertEqual(len(drafts), 1)
        self.assertIn("Finance digest", drafts[0]["text"])

    def test_alert_flag(self):
        from brain.finance_digest_pipeline import run_pipeline
        quiet = run_pipeline(self.sample, out_dir=self.out, threshold=0)
        self.assertEqual(quiet["alert"], "")
        loud = run_pipeline(self.sample, out_dir=self.out, threshold=10)
        self.assertIn("threshold", loud["alert"])

    def test_latest_manifest(self):
        from brain.finance_digest_pipeline import run_pipeline, latest_manifest
        m = run_pipeline(self.sample, out_dir=self.out)
        last = latest_manifest()
        self.assertTrue(last["ok"])
        self.assertEqual(last["out_dir"], m["out_dir"])

    def test_latest_manifest_empty_root(self):
        from brain.finance_digest_pipeline import latest_manifest
        empty = tempfile.mkdtemp(dir=self.tmp)
        self.assertFalse(latest_manifest(empty)["ok"])


class RegistryTests(unittest.TestCase):
    def test_tool_registered(self):
        from brain import tool_registry as tr
        self.assertIn("finance_digest", tr.TOOLS)
        self.assertIn("finance_digest", tr._CATEGORIES["Money & Markets"])

    def test_tool_help(self):
        from brain import tool_registry as tr
        res = tr.TOOLS["finance_digest"]["func"](op="help")
        self.assertIn("run", res["ops"])

    def test_tool_sample_dry_run(self):
        from brain import tool_registry as tr
        tmp = tempfile.mkdtemp(prefix="fd_tool_")
        try:
            res = tr.TOOLS["finance_digest"]["func"](op="sample", out_dir=tmp)
            self.assertTrue(res["ok"])
            self.assertFalse(res["sent"])
            self.assertEqual(len(res["files"]), 2)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
