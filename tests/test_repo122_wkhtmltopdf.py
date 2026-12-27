"""Offline CLI-boundary tests for repo #122; no fake live render claims."""
from __future__ import annotations

from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from brain import repo122_wkhtmltopdf as repo122


class Repo122WkhtmltopdfTests(unittest.TestCase):
    def test_metadata_license_and_unavailable_binary(self) -> None:
        with patch.object(repo122.shutil, "which", return_value=None):
            info = repo122.info()
        self.assertEqual(info["number"], 122)
        self.assertEqual(info["license"], "LGPL-3.0-or-later")
        self.assertEqual(info["repo"], "https://github.com/wkhtmltopdf/wkhtmltopdf")
        self.assertFalse(info["executable_available"])
        self.assertIsNone(info["executable"])
        root = Path(repo122.__file__).resolve().parent.parent / "integrations" / "repo122-wkhtmltopdf"
        self.assertTrue((root / "LICENSE.wkhtmltopdf").is_file())
        self.assertTrue((root / "AUTHORS").is_file())

    def test_cli_construction_temp_output_and_safe_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            output = root / "out.pdf"
            fake_exe = root / "wkhtmltopdf.exe"
            fake_exe.write_bytes(b"test double, not upstream code")

            def fake_run(args, **kwargs):
                Path(args[-1]).write_bytes(b"%PDF-1.4\nfake test payload\n%%EOF\n")
                return SimpleNamespace(returncode=0, stdout="", stderr="")

            with patch.object(repo122.subprocess, "run", side_effect=fake_run) as run:
                result = repo122.render_html_pdf(
                    output,
                    html="<html><body>OKTIMAS</body></html>",
                    executable=fake_exe,
                    disable_javascript=True,
                )
            self.assertTrue(result["ok"])
            self.assertTrue(output.read_bytes().startswith(b"%PDF-"))
            args = run.call_args.args[0]
            kwargs = run.call_args.kwargs
            self.assertFalse(kwargs["shell"])
            self.assertEqual(kwargs["input"], "<html><body>OKTIMAS</body></html>")
            self.assertIn("--disable-javascript", args)
            self.assertIn("--disable-local-file-access", args)
            self.assertIn("--proxy", args)
            self.assertIn("--proxy-hostname-lookup", args)
            self.assertNotIn("--enable-local-file-access", args)
            self.assertNotIn("--allow", args)
            self.assertNotIn("--run-script", args)
            self.assertFalse(any(Path(td).glob(".oktimas-wkhtmltopdf-*")))

    def test_no_overwrite_no_remote_source_no_partial_output(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            output = root / "out.pdf"
            output.write_bytes(b"original")
            with self.assertRaises(FileExistsError):
                repo122.render_html_pdf(output, html="x", executable=root / "missing")
            self.assertEqual(output.read_bytes(), b"original")
            with self.assertRaises(ValueError):
                repo122.render_html_pdf(root / "remote.pdf", source_path="https://example.com/x.html")
            with self.assertRaises(ValueError):
                repo122.render_html_pdf(root / "x.pdf", html="x", source_path=root / "x.html")

            original = output.read_bytes()
            fake_exe = root / "fake.exe"
            fake_exe.write_bytes(b"x")
            with patch.object(repo122.subprocess, "run", return_value=SimpleNamespace(returncode=1, stdout="", stderr="boom")):
                result = repo122.tool_render_pdf(output_path=str(root / "new.pdf"), html="x", executable=str(fake_exe))
            self.assertFalse(result["ok"])
            self.assertFalse((root / "new.pdf").exists())
            self.assertEqual(output.read_bytes(), original)

    def test_missing_executable_is_honest(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            result = repo122.tool_render_pdf(
                output_path=str(Path(td) / "x.pdf"), html="x", executable=str(Path(td) / "not-there")
            )
            self.assertFalse(result["ok"])
            self.assertIn("executable not found", result["error"])


if __name__ == "__main__":
    unittest.main()
