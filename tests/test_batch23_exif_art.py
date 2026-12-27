"""Offline tests — batch 23 (ExifTool/Pillow EXIF #538, Atomic Red Team #495)."""
from __future__ import annotations

import io
import unittest

from brain import atomic_red_team_integration as art
from brain import exiftool_integration as exif


def _jpeg_with_exif() -> bytes:
    from PIL import Image

    img = Image.new("RGB", (8, 8), (120, 30, 30))
    ex = Image.Exif()
    ex[0x010F] = "TestMake"        # Make
    ex[0x0110] = "TestModel"       # Model
    ex[0x0131] = "OKTIMAS"         # Software
    buf = io.BytesIO()
    img.save(buf, format="JPEG", exif=ex.tobytes())
    return buf.getvalue()


ATR = """attack_technique: T1059.001
display_name: PowerShell
atomic_tests:
- name: Run PowerShell command
  description: Executes a PowerShell one-liner.
  supported_platforms:
  - windows
  executor:
    name: powershell
    command: Write-Host hi
    cleanup_command: Remove-Item x
  elevation_required: false
- name: Run via cmd
  supported_platforms:
  - windows
  - linux
  executor:
    name: sh
    command: echo hi
  elevation_required: true
"""


class ExifTests(unittest.TestCase):
    def test_read_bytes(self) -> None:
        out = exif.read_exif(_jpeg_with_exif())
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["format"], "JPEG")
        self.assertEqual(out["interesting"].get("Make"), "TestMake")
        self.assertEqual(out["interesting"].get("Model"), "TestModel")
        self.assertEqual(out["privacy"]["has_software"], True)
        self.assertFalse(out["privacy"]["has_gps"])
        self.assertGreaterEqual(out["privacy_risk"], 1)  # software tag present

    def test_errors(self) -> None:
        self.assertFalse(exif.read_exif("C:/definitely/not/here.jpg")["ok"])
        self.assertFalse(exif.read_exif(b"not an image")["ok"])


class AtomicTests(unittest.TestCase):
    def test_parse(self) -> None:
        out = art.parse_atomic(ATR)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["technique"], "T1059.001")
        self.assertEqual(out["tests"], 2)
        first = out["items"][0]
        self.assertEqual(first["executor"], "powershell")
        self.assertTrue(first["has_command"])
        self.assertTrue(first["cleanup"])
        self.assertEqual(first["platforms"], ["windows"])

    def test_summary(self) -> None:
        tests = art.parse_atomic(ATR)["items"]
        out = art.summary(tests)
        self.assertEqual(out["tests"], 2)
        self.assertEqual(out["elevation_required"], 1)
        platforms = {row["value"]: row["count"] for row in out["by_platform"]}
        self.assertEqual(platforms["windows"], 2)
        self.assertEqual(platforms["linux"], 1)
        self.assertEqual(out["by_executor"][0]["value"] in ("powershell", "sh"), True)

    def test_errors(self) -> None:
        self.assertFalse(art.parse_atomic(42)["ok"])
        self.assertFalse(art.parse_atomic("not: [valid")["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertEqual(art.info()["license"], "MIT")
        self.assertIn("GPL", exif.info()["license"])
        self.assertTrue(art.info()["available"])


if __name__ == "__main__":
    unittest.main()
