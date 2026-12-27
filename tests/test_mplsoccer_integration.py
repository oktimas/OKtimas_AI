"""Offline tests — mplsoccer (repo #53) pitch rendering."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from brain import mplsoccer_integration as ms

PNG_SIG = b"\x89PNG\r\n\x1a\n"


class MetadataTests(unittest.TestCase):
    def test_info_mit(self) -> None:
        info = ms.info()
        self.assertEqual(info["number"], 53)
        self.assertEqual(info["repo"], "https://github.com/andrewRowlinson/mplsoccer")
        self.assertEqual(info["license"], "MIT")
        self.assertTrue(info["available"])
        self.assertIn("statsbomb", info["pitch_types"])
        self.assertIn("soccer_pitch", info["native_tools"])


class RenderTests(unittest.TestCase):
    def test_real_png(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "pitch.png"
            result = ms.render_pitch(str(out), dpi=50)
            self.assertTrue(result["ok"], result)
            data = out.read_bytes()
            self.assertTrue(data.startswith(PNG_SIG))
            self.assertGreater(len(data), 1000)
            self.assertEqual(result["pitch_type"], "statsbomb")

    def test_half_pitch_and_points(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "half.png"
            result = ms.render_pitch(str(out), half=True, dpi=40,
                                     points=[(10, 20), (30, 40)])
            self.assertTrue(result["ok"], result)
            self.assertEqual(result["points"], 2)
            self.assertTrue(result["half"])

    def test_no_overwrite(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "pitch.png"
            self.assertTrue(ms.render_pitch(str(out), dpi=40)["ok"])
            original = out.read_bytes()
            second = ms.render_pitch(str(out), dpi=40)
            self.assertFalse(second["ok"])
            self.assertIn("refusing to overwrite", second["error"])
            self.assertEqual(out.read_bytes(), original)

    def test_overwrite_flag(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "pitch.png"
            self.assertTrue(ms.render_pitch(str(out), dpi=40)["ok"])
            self.assertTrue(ms.render_pitch(str(out), dpi=40, overwrite=True)["ok"])

    def test_validation_errors(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            self.assertFalse(ms.render_pitch(str(Path(td) / "x.jpg"))["ok"])
            self.assertFalse(ms.render_pitch(str(Path(td) / "missing" / "x.png"))["ok"])
            self.assertFalse(ms.render_pitch(str(Path(td) / "x.png"),
                                             pitch_type="not-a-pitch")["ok"])
            self.assertFalse(ms.render_pitch(str(Path(td) / "x.png"),
                                             points=[("a", "b")])["ok"])
            self.assertFalse(ms.render_pitch(str(Path(td) / "x.png"),
                                             line_color="not a colour")["ok"])

    def test_all_pitch_types_render(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            for kind in ("opta", "wyscout"):
                out = Path(td) / f"{kind}.png"
                self.assertTrue(ms.render_pitch(str(out), pitch_type=kind, dpi=30)["ok"])


class ToolTests(unittest.TestCase):
    def test_tools(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out = str(Path(td) / "p.png")
            self.assertTrue(ms.tool_pitch(out, dpi=30)["ok"])
        self.assertEqual(ms.tool_info()["name"], "mplsoccer")


if __name__ == "__main__":
    unittest.main()
