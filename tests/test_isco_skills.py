# -*- coding: utf-8 -*-
"""ISCO-08 builder tests — offline, synthetic tiny xlsx (no ILO download).

Synthetic workbook inline strings ke saath banai jati hai, is liye test real
parser path (zipfile + XML) cover karta hai. Real skills_world/ nahi chhoota.
"""
import importlib.util
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "build_isco_skills.py"

HEADER = ["Level", "ISCO 08 Code", "Title EN", "Definition", "Tasks include",
          "Included occupations", "Excluded occupations", "Notes"]

ROWS = [
    HEADER,
    ["1", "2", "Professionals", "Professionals do professional things.",
     "Tasks performed by professionals usually include: thinking.", "", "", ""],
    ["3", "221", "Medical Doctors", "Medical doctors diagnose and treat.",
     "Tasks performed usually include: examining.", "", "", ""],
    ["4", "2211", "Generalist Medical Practitioners",
     "Generalist medical practitioners diagnose and treat patients.",
     "Tasks include -\n(a)  examine patients;\n(b)  order laboratory tests.",
     "Examples of the occupations classified here:\n- General practitioner",
     "Some related occupations classified elsewhere:\n- Surgeon - 2212", ""],
    ["4", "2212", "Specialist Physicians",
     "Specialist physicians diagnose and treat specialised conditions.",
     "Tasks include -\n(a)  assess referrals.",
     "Examples of the occupations classified here:\n- Cardiologist", "", ""],
]


def _col(i):
    n, out = i + 1, ""
    while n:
        n, rem = divmod(n - 1, 26)
        out = chr(65 + rem) + out
    return out


def _esc(v):
    return (str(v).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def _make_xlsx(path: Path, rows) -> None:
    body = []
    for ri, row in enumerate(rows, 1):
        cells = "".join(
            '<c r="%s%d" t="inlineStr"><is><t xml:space="preserve">%s</t></is></c>'
            % (_col(ci), ri, _esc(v)) for ci, v in enumerate(row) if v != ""
        )
        body.append('<row r="%d">%s</row>' % (ri, cells))
    sheet = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        "<sheetData>%s</sheetData></worksheet>" % "".join(body)
    )
    # khali Sheet1 + asli sheet2 -> builder sabse badi sheet chunta hai
    empty = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        "<sheetData/></worksheet>"
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("xl/worksheets/sheet1.xml", empty)
        zf.writestr("xl/worksheets/sheet2.xml", sheet)


def _load():
    spec = importlib.util.spec_from_file_location("isco_builder", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class IscoBuilderTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)
        self.xlsx = base / "isco08.xlsx"
        _make_xlsx(self.xlsx, ROWS)
        self.out = base / "skills_world"
        self.mod = _load()
        self.mod.OUT = self.out
        self.mod.XLSX_CANDIDATES = (str(self.xlsx),)

    def _run(self, *args):
        import contextlib
        import io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = self.mod.main(list(args))
        return code, buf.getvalue()

    def test_builds_unit_groups_only(self):
        code, out = self._run()
        self.assertEqual(code, 0, out)
        root = self.out / "isco-08"
        self.assertTrue((root / "generalist-medical-practitioners" / "SKILL.md").is_file())
        self.assertTrue((root / "specialist-physicians" / "SKILL.md").is_file())
        # levels 1/3 aggregates skills nahi bante
        self.assertFalse((root / "professionals").exists())
        self.assertFalse((root / "medical-doctors").exists())

    def test_content_steps_excluded_hierarchy(self):
        code, out = self._run()
        self.assertEqual(code, 0, out)
        text = (self.out / "isco-08" / "generalist-medical-practitioners" / "SKILL.md").read_text(
            encoding="utf-8")
        self.assertTrue(text.startswith("---"))
        self.assertIn("license: CC-BY-4.0", text)
        self.assertIn("1. examine patients.", text)
        self.assertIn("2. order laboratory tests.", text)
        self.assertIn("- Surgeon (2212)", text)
        self.assertIn("Professionals > Medical Doctors", text)
        self.assertIn("Trust note", text)

    def test_dedupe_against_other_collection(self):
        pre = self.out / "esco" / "generalist-medical-practitioners"
        pre.mkdir(parents=True)
        (pre / "SKILL.md").write_text("---\nname: x\n---\n", encoding="utf-8")
        code, out = self._run()
        self.assertEqual(code, 0, out)
        self.assertIn("deduped 1", out)
        self.assertFalse((self.out / "isco-08" / "generalist-medical-practitioners").exists())
        self.assertTrue((self.out / "isco-08" / "specialist-physicians").is_dir())

    def test_idempotent_and_check_mode(self):
        code, out = self._run("--check")
        self.assertEqual(code, 1, out)  # kuch build nahi hua -> stale
        code, out = self._run()
        self.assertEqual(code, 0, out)
        code, out = self._run()
        self.assertIn("written 0", out)
        code, out = self._run("--check")
        self.assertEqual(code, 0, out)


if __name__ == "__main__":
    unittest.main()
