"""Phase 3/4 module tests — screen_v2, docs_intelligence, vision_v2,
command_palette, crash_reporting, installer_builder.

Modules are loaded by file path (importlib) to avoid the heavy
tools/__init__ import chain (ccxt -> brain -> firebase warnings).
"""
import importlib.util
import os
import sys
import tempfile
import shutil
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

MINIMAL_PNG = bytes.fromhex(
    "89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c489"
    "0000000a49444154789c63000100000500010d0a2db40000000049454e44ae426082"
)


def _load(name, rel_path):
    path = os.path.join(ROOT, rel_path)
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _load_guardrails():
    try:
        gv2 = _load("guardrails_v2_test", os.path.join("tools", "guardrails_v2.py"))
        return gv2.GuardrailsV2()
    except Exception:
        return None


GUARDRAILS = _load_guardrails()


class ScreenV2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("screen_v2_test", os.path.join("tools", "screen_v2.py"))

    def test_clean_capture(self):
        monitor = self.mod.ScreenMonitor()
        result = monitor.capture_and_evaluate("Opening a harmless document")
        self.assertEqual(result.safety_status, self.mod.ScreenStatus.CLEAN)
        self.assertFalse(result.blocked)

    def test_pii_capture_flags_review(self):
        if GUARDRAILS is None:
            self.skipTest("guardrails_v2 unavailable")
        monitor = self.mod.ScreenMonitor(guardrails=GUARDRAILS)
        result = monitor.capture_and_evaluate(
            "User entered email john@example.com and password: Secret123"
        )
        self.assertIn(
            result.safety_status,
            (self.mod.ScreenStatus.REVIEW, self.mod.ScreenStatus.BLOCK),
        )

    def test_stats(self):
        monitor = self.mod.ScreenMonitor()
        monitor.capture_and_evaluate("one")
        monitor.capture_and_evaluate("two")
        stats = monitor.get_stats()
        self.assertEqual(stats["total_captures"], 2)


class DocsIntelligenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("docs_intelligence_test", os.path.join("tools", "docs_intelligence.py"))

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp(prefix="oktimas_docs_")
        self.doc_path = os.path.join(self.tmpdir, "sample.md")
        with open(self.doc_path, "w", encoding="utf-8") as f:
            f.write(
                "# Oktopus Sample\n\n"
                "OKTIMAS guardrails are enforced in the brain layer.\n"
                "Contact: user@example.com or visit https://example.com/docs\n"
                "Date: 2026-11-26\n"
            )

    def tearDown(self):
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_index_search_entities_summary(self):
        di = self.mod.DocsIntelligence(guardrails=GUARDRAILS)
        record = di.index_document(self.doc_path)
        self.assertEqual(record.doc_type, self.mod.DocType.MD)
        self.assertGreater(record.word_count, 10)

        hits = di.search("guardrails")
        self.assertGreaterEqual(len(hits), 1)

        ents = di.extract_entities(record.doc_id)
        self.assertIn("user@example.com", ents["emails"])
        self.assertTrue(any("example.com/docs" in u for u in ents["urls"]))

        summary = di.summarize(record.doc_id)
        self.assertTrue(len(summary) > 0)
        self.assertGreaterEqual(di.get_stats()["total_documents"], 1)

    def test_missing_file_raises(self):
        di = self.mod.DocsIntelligence()
        with self.assertRaises(FileNotFoundError):
            di.index_document(os.path.join(self.tmpdir, "nope.md"))

    def test_unsupported_extension_raises(self):
        di = self.mod.DocsIntelligence()
        bad = os.path.join(self.tmpdir, "code.py")
        with open(bad, "w", encoding="utf-8") as f:
            f.write("print('x')\n")
        with self.assertRaises(ValueError):
            di.index_document(bad)


class VisionV2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("vision_v2_test", os.path.join("tools", "vision_v2.py"))

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp(prefix="oktimas_vision_")
        self.img = os.path.join(self.tmpdir, "tiny.png")
        with open(self.img, "wb") as f:
            f.write(MINIMAL_PNG)

    def tearDown(self):
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_metadata_and_describe(self):
        v = self.mod.VisionV2()
        meta = v.load_image(self.img)
        self.assertGreater(meta.size_bytes, 0)
        desc = v.describe(self.img)
        self.assertGreaterEqual(len(desc.labels), 1)

    def test_safety_scan_hold_and_approve(self):
        v = self.mod.VisionV2(guardrails=GUARDRAILS)
        result = v.safety_scan(self.img, labels=["passport_sample"])
        self.assertEqual(result.status, self.mod.VisionStatus.HOLD)
        self.assertIsNotNone(result.hold_token)
        self.assertTrue(v.approve_hold(result.hold_token))
        self.assertEqual(v.get_stats()["pending_holds"], 0)

    def test_safety_scan_hold_and_reject(self):
        v = self.mod.VisionV2()
        result = v.safety_scan(self.img, labels=["credit_card"])
        self.assertEqual(result.status, self.mod.VisionStatus.HOLD)
        self.assertTrue(v.reject_hold(result.hold_token))
        self.assertEqual(v.get_stats()["pending_holds"], 0)

    def test_missing_image_raises(self):
        v = self.mod.VisionV2()
        with self.assertRaises(FileNotFoundError):
            v.load_image(os.path.join(self.tmpdir, "missing.png"))


class CommandPaletteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("command_palette_test", os.path.join("tools", "command_palette.py"))

    def test_default_palette_search_and_execute(self):
        palette = self.mod.build_default_palette()
        self.assertGreaterEqual(len(palette.list_commands()), 4)
        names = [c.name for c in palette.search("stat")]
        self.assertIn("status", names)
        result = palette.execute("status")
        self.assertTrue(result.ok)

    def test_permission_gate_blocks(self):
        palette = self.mod.CommandPalette(
            permission_gate=lambda cmd: "danger" not in cmd.scopes
        )
        palette.register("rm", "delete things", lambda: "deleted", ["danger"])
        result = palette.execute("rm")
        self.assertTrue(result.blocked)
        self.assertFalse(result.ok)

    def test_unknown_command(self):
        palette = self.mod.CommandPalette()
        result = palette.execute("does-not-exist")
        self.assertFalse(result.ok)
        self.assertIn("Unknown command", result.error)

    def test_handler_exception_is_captured(self):
        palette = self.mod.CommandPalette()

        def boom():
            raise RuntimeError("boom")

        palette.register("boom", "always fails", boom)
        result = palette.execute("boom")
        self.assertFalse(result.ok)
        self.assertIn("RuntimeError", result.error)

    def test_stats(self):
        palette = self.mod.build_default_palette()
        palette.execute("status")
        stats = palette.get_stats()
        self.assertGreaterEqual(stats["executions"], 1)
        self.assertGreaterEqual(stats["ok"], 1)


class CrashReportingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("crash_reporting_test", os.path.join("tools", "crash_reporting.py"))

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp(prefix="oktimas_crash_")

    def tearDown(self):
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_capture_and_persist(self):
        reporter = self.mod.CrashReporter(report_dir=self.tmpdir)
        try:
            raise ValueError("test crash")
        except ValueError as exc:
            record = reporter.capture_exception(exc, context={"t": 1})
        self.assertEqual(record.exc_type, "ValueError")
        reports = reporter.list_reports()
        self.assertGreaterEqual(len(reports), 1)
        data = reporter.read_report(reports[0])
        self.assertIsNotNone(data)
        self.assertEqual(data["exc_type"], "ValueError")

    def test_hooks_install_and_uninstall(self):
        reporter = self.mod.CrashReporter(report_dir=self.tmpdir)
        self.assertTrue(reporter.install_hooks())
        self.assertFalse(reporter.install_hooks())  # already installed
        self.assertTrue(reporter.uninstall_hooks())
        self.assertFalse(reporter.uninstall_hooks())

    def test_redaction_when_guardrails_present(self):
        if GUARDRAILS is None:
            self.skipTest("guardrails_v2 unavailable")
        reporter = self.mod.CrashReporter(report_dir=self.tmpdir, guardrails=GUARDRAILS)
        try:
            raise ValueError("crash carrying john@example.com")
        except ValueError as exc:
            record = reporter.capture_exception(exc)
        self.assertTrue(record.redacted)
        self.assertNotIn("john@example.com", record.exc_message)

    def test_stats(self):
        reporter = self.mod.CrashReporter(report_dir=self.tmpdir)
        try:
            raise KeyError("k")
        except KeyError as exc:
            reporter.capture_exception(exc)
        stats = reporter.get_stats()
        self.assertEqual(stats["captured_total"], 1)
        self.assertGreaterEqual(stats["stored_reports"], 1)


class InstallerBuilderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("installer_builder_test", os.path.join("tools", "installer_builder.py"))

    def test_layout_valid(self):
        builder = self.mod.InstallerBuilder(project_root=ROOT)
        report = builder.validate_layout()
        self.assertTrue(report.ok, "missing files=%s dirs=%s" % (
            report.missing_files, report.missing_dirs))

    def test_dry_run_build(self):
        builder = self.mod.InstallerBuilder(project_root=ROOT)
        report = builder.build_release(dest_dir="dist", dry_run=True)
        self.assertTrue(report.ok)
        self.assertGreater(report.file_count, 500)
        self.assertLess(report.file_count, 120000)  # repo 2026-12-06: ~57k (world-skills wave + archives)
        self.assertGreater(report.total_bytes, 0)

    def test_invalid_layout(self):
        tmpdir = tempfile.mkdtemp(prefix="oktimas_empty_")
        try:
            builder = self.mod.InstallerBuilder(project_root=tmpdir)
            report = builder.validate_layout()
            self.assertFalse(report.ok)
            self.assertIn("main.py", report.missing_files)
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
