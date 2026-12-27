"""Offline tests for the optional Marker CLI adapter."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import marker_integration as marker


class MarkerIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.pdf = Path(self.temp.name) / "sample.pdf"
        self.pdf.write_bytes(b"%PDF-1.4 test")
        self.ack = patch.dict(os.environ, {"OKTIMAS_MARKER_MODEL_LICENSE_ACK": "1"})
        self.ack.start()
        self.addCleanup(self.ack.stop)

    def test_status_is_truthful_without_cli(self):
        with patch.object(marker, "executable", return_value=None):
            status = marker.marker_status()
        self.assertFalse(status["cli_available"])
        self.assertEqual(status["code_license"], "Apache-2.0")
        self.assertIn("OpenRAIL-M", status["model_license"])
        self.assertTrue(status["offline_only"])

    def test_conversion_requires_approval(self):
        with patch.object(marker, "executable", return_value="marker_single"):
            with self.assertRaisesRegex(marker.MarkerError, "approved=True"):
                marker.convert_document(self.pdf, approved=False)

    def test_conversion_requires_model_license_acknowledgement(self):
        with patch.dict(os.environ, {"OKTIMAS_MARKER_MODEL_LICENSE_ACK": "0"}):
            with patch.object(marker, "executable", return_value="marker_single"):
                with self.assertRaisesRegex(marker.MarkerError, "Review Marker MODEL_LICENSE"):
                    marker.convert_document(self.pdf, approved=True)

    def test_rejects_bad_input_format_and_unsafe_mode(self):
        with patch.object(marker, "executable", return_value="marker_single"):
            text_file = Path(self.temp.name) / "notes.txt"
            text_file.write_text("text", encoding="utf-8")
            with self.assertRaisesRegex(marker.MarkerError, "PDF and image"):
                marker.convert_document(text_file, approved=True)
            with self.assertRaisesRegex(marker.MarkerError, "Mode must be"):
                marker.convert_document(self.pdf, mode="vllm", approved=True)
            with self.assertRaisesRegex(marker.MarkerError, "Page range"):
                marker.convert_document(self.pdf, page_range="--help", approved=True)

    def test_runs_marker_offline_with_shell_disabled(self):
        completed = type("Completed", (), {
            "returncode": 0, "stdout": "# parsed", "stderr": ""
        })()
        with patch.object(marker, "executable", return_value="marker_single"), \
                patch.object(marker.subprocess, "run", return_value=completed) as run:
            result = marker.convert_document(
                self.pdf, output_format="markdown", page_range="0,2-4",
                approved=True,
            )
        self.assertTrue(result["ok"])
        self.assertEqual(result["text"], "# parsed")
        args, kwargs = run.call_args
        self.assertEqual(args[0][0], "marker_single")
        self.assertIn("--stdout", args[0])
        self.assertIn("--disable_multiprocessing", args[0])
        self.assertEqual(args[0][-2:], ["--page_range", "0,2-4"])
        self.assertFalse(kwargs["shell"])
        self.assertEqual(kwargs["env"]["HF_HUB_OFFLINE"], "1")
        self.assertEqual(kwargs["env"]["TRANSFORMERS_OFFLINE"], "1")

    def test_surfaces_cli_failure_and_timeout(self):
        failed = type("Completed", (), {
            "returncode": 2, "stdout": "", "stderr": "model unavailable"
        })()
        with patch.object(marker, "executable", return_value="marker_single"), \
                patch.object(marker.subprocess, "run", return_value=failed):
            with self.assertRaisesRegex(marker.MarkerError, "model unavailable"):
                marker.convert_document(self.pdf, approved=True)
        with patch.object(marker, "executable", return_value="marker_single"), \
                patch.object(marker.subprocess, "run",
                             side_effect=marker.subprocess.TimeoutExpired("marker", 1)):
            with self.assertRaisesRegex(marker.MarkerError, "timed out"):
                marker.convert_document(self.pdf, approved=True)

    def test_tool_registry_discovers_marker(self):
        from brain.tool_registry import TOOLS
        self.assertIn("marker", TOOLS)
        self.assertEqual(TOOLS["marker"]["func"](op="check")["name"], "Marker PDF")


if __name__ == "__main__":
    unittest.main()
