import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.skill_packs import registry
from brain.skill_packs import pdf_tools
from brain.skill_packs import docx_tools
from brain.skill_packs import xlsx_tools
from brain.skill_packs import briefing
from brain.skill_packs import automation
from brain.skill_packs import research_pack


def _write_pdf(path, text):
    from fpdf import FPDF
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    pdf.cell(0, 10, text)
    pdf.output(str(path))


class TestSkillRegistry(unittest.TestCase):

    def test_all_packs_discovered(self):
        names = {skill["name"] for skill in registry.list_skills()}
        expected = {
            "pdf", "docx", "xlsx", "research", "executive-briefing",
            "action-creator", "listener-creator",
        }
        self.assertTrue(expected.issubset(names), expected - names)

    def test_search_and_activate(self):
        self.assertEqual(registry.search("fill pdf form fields")[0], "pdf")
        self.assertEqual(registry.search("create excel workbook formulas")[0], "xlsx")

        skill = registry.activate("merge two pdf files and rotate pages")
        self.assertIsNotNone(skill)
        self.assertEqual(skill["name"], "pdf")
        self.assertIn("SKILL ACTIVE", skill["directive"])
        self.assertGreater(len(skill["directive"]), 200)

    def test_get_skill(self):
        skill = registry.get_skill("docx")
        self.assertIsNotNone(skill)
        self.assertTrue(skill["keywords"])
        self.assertIsNone(registry.get_skill("does-not-exist"))


class TestPdfTools(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.pdf = self.dir / "alpha.pdf"
        _write_pdf(self.pdf, "OKTIMAS ALPHA quarterly report")

    def tearDown(self):
        self.tmp.cleanup()

    def test_info_and_extract(self):
        meta = pdf_tools.info(self.pdf)
        self.assertEqual(meta["pages"], 1)
        self.assertGreater(meta["size_bytes"], 0)

        text = pdf_tools.extract_text(self.pdf)
        self.assertEqual(text["pages_read"], 1)
        self.assertIn("OKTIMAS ALPHA", text["text"].upper())

    def test_search(self):
        result = pdf_tools.search(self.pdf, "quarterly")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["hits"][0]["page"], 1)

    def test_merge_split_rotate_metadata(self):
        merged = pdf_tools.merge([self.pdf, self.pdf], out=self.dir / "merged.pdf")
        self.assertEqual(merged["pages"], 2)

        parts = pdf_tools.split(merged["out"], out_dir=self.dir / "split")
        self.assertEqual(parts["count"], 2)
        self.assertTrue(all(Path(item).is_file() for item in parts["files"]))

        rotated = pdf_tools.rotate(self.pdf, degrees=90, out=self.dir / "rotated.pdf")
        self.assertEqual(rotated["rotated"], 1)
        self.assertTrue(Path(rotated["out"]).is_file())

        stamped = pdf_tools.set_metadata(
            self.pdf, out=self.dir / "meta.pdf", title="Alpha Report",
            author="OKTIMAS",
        )
        again = pdf_tools.info(stamped["out"])
        self.assertEqual(again["title"], "Alpha Report")
        self.assertEqual(again["author"], "OKTIMAS")

    def test_unknown_input_rejected(self):
        with self.assertRaises(ValueError):
            pdf_tools.resolve_input("")
        with self.assertRaises(ValueError):
            pdf_tools.search(self.pdf, "")


class TestDocxTools(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_create_read_replace_table(self):
        created = docx_tools.create(
            out=self.dir / "report.docx",
            title="OKTIMAS Report",
            blocks=[
                {"type": "heading", "text": "Overview", "level": 1},
                {"type": "paragraph", "text": "Hello world from OKTIMAS."},
                {"type": "bullet", "text": "Point one"},
                {"type": "number", "text": "Step one"},
                {"type": "table", "rows": [["Metric", "Value"], ["Uptime", "99.9%"]]},
                {"type": "pagebreak"},
                {"type": "paragraph", "text": "Appendix"},
            ],
            footer="Confidential",
        )
        self.assertTrue(Path(created["out"]).is_file())

        loaded = docx_tools.read(created["out"])
        self.assertIn("Hello world from OKTIMAS.", loaded["text"])
        self.assertEqual(loaded["tables"], 1)

        edited = docx_tools.replace(
            created["out"], {"Hello world": "Salaam world"},
            out=self.dir / "edited.docx",
        )
        self.assertEqual(edited["replacements"], 1)
        self.assertIn("Salaam world", docx_tools.read(edited["out"])["text"])

        table = docx_tools.add_table(
            created["out"], [["Name", "Score"], ["Hassan", "100"]],
            out=self.dir / "table.docx",
        )
        self.assertEqual(table["rows"], 2)
        self.assertEqual(docx_tools.read(table["out"])["tables"], 2)

    def test_create_requires_blocks(self):
        with self.assertRaises(ValueError):
            docx_tools.create(out=self.dir / "bad.docx", blocks="nope")

    def test_comment_requires_text(self):
        created = docx_tools.create(
            out=self.dir / "c.docx",
            blocks=[{"type": "paragraph", "text": "Review this line."}],
        )
        with self.assertRaises(ValueError):
            docx_tools.comment(created["out"], "")


class TestXlsxTools(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.book = self.dir / "model.xlsx"
        xlsx_tools.create(
            out=self.book,
            sheets=[
                {
                    "name": "Model",
                    "rows": [
                        [10, 20, "=SUM(A1:A2)"],
                        ["=B1*3", '=IF(A1>5,"high","low")',
                         '=IFERROR(A1/0,"safe")'],
                        ['=IF(A1>100,"big")', '=CONCAT("Q",LEN(B1))', "=ROUND(C1/4,2)"],
                    ],
                },
                {"name": "Extra", "rows": [["=Model!C1+1"]]},
            ],
        )

    def tearDown(self):
        self.tmp.cleanup()

    def test_info(self):
        report = xlsx_tools.info(self.book)
        self.assertEqual([sheet["name"] for sheet in report["sheets"]], ["Model", "Extra"])
        self.assertEqual(report["sheets"][0]["formulas"], 7)

    def test_recalc_values(self):
        result = xlsx_tools.recalc(self.book)
        values = result["values"]
        self.assertEqual(values["Model!C1"], 70)
        self.assertEqual(values["Model!A2"], 60)
        self.assertEqual(values["Model!B2"], "high")
        self.assertEqual(values["Model!C2"], "safe")
        self.assertEqual(values["Model!C3"], 17.5)
        self.assertEqual(values["Extra!A1"], 71)
        self.assertFalse(result["errors"])

        saved = xlsx_tools.recalc(self.book, out=self.dir / "values.xlsx")
        self.assertTrue(Path(saved["values_path"]).is_file())

    def test_validate_flags_division_by_zero(self):
        bad = self.dir / "bad.xlsx"
        xlsx_tools.create(
            out=bad,
            sheets=[{"name": "Sheet1", "rows": [[0, "=1/A1"]]}],
        )
        report = xlsx_tools.validate(bad)
        self.assertFalse(report["ok"])
        self.assertIn("Sheet1!B1", report["errors"])
        self.assertEqual(report["errors"]["Sheet1!B1"]["error"], "#DIV/0!")

    def test_cycle_detection(self):
        cyc = self.dir / "cycle.xlsx"
        xlsx_tools.create(
            out=cyc,
            sheets=[{"name": "Sheet1", "rows": [["=B1", "=A1"]]}],
        )
        report = xlsx_tools.validate(cyc)
        self.assertFalse(report["ok"])
        self.assertEqual(report["errors"]["Sheet1!A1"]["error"], "#CYCLE!")


class TestBriefing(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_render_brief_has_bluf(self):
        text = briefing.render_brief(
            topic="Market Entry",
            bottom_line="Enter now via partnership.",
            findings=["TAM is growing 18% YoY"],
            actions=["Sign LOI with Acme"],
            sources=["https://example.com/report"],
        )
        self.assertIn("EXECUTIVE BRIEFING: Market Entry", text)
        self.assertIn("BOTTOM LINE", text)
        self.assertIn("Enter now via partnership.", text)
        self.assertIn("KEY FINDINGS", text)
        self.assertIn("Sign LOI with Acme", text)

    def test_executive_brief_docx(self):
        result = briefing.executive_brief(
            topic="Cost Program",
            bottom_line="Cut 12% opex in two quarters.",
            findings=["Vendor spend is 34% of opex"],
            docx_path=self.dir / "brief.docx",
        )
        self.assertTrue(Path(result["docx_path"]).is_file())
        loaded = docx_tools.read(result["docx_path"])
        self.assertIn("Cut 12% opex", loaded["text"])
        self.assertIn("Vendor spend", loaded["text"])


class TestAutomation(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.store = self.dir / "automation.json"
        self._old_env = os.environ.get("OKTIMAS_AUTOMATION_STORE")
        os.environ["OKTIMAS_AUTOMATION_STORE"] = str(self.store)
        self.calls = []

    def tearDown(self):
        if self._old_env is None:
            os.environ.pop("OKTIMAS_AUTOMATION_STORE", None)
        else:
            os.environ["OKTIMAS_AUTOMATION_STORE"] = self._old_env
        self.tmp.cleanup()

    def _handlers(self):
        return {"notify": lambda text="", **_: self.calls.append(text) or "sent"}

    def test_action_run_with_substitution(self):
        action = automation.create_action(
            name="Daily ping",
            description="Ping the owner",
            params=["name"],
            steps=[{"op": "notify", "text": "Hello {name}"}],
        )
        self.assertEqual(automation.list_actions()[0]["name"], "Daily ping")

        preview = automation.run_action(action["id"], {"name": "Hassan"}, dry_run=True)
        self.assertEqual(preview["results"][0]["payload"]["text"], "Hello Hassan")
        self.assertFalse(preview["results"][0]["executed"])
        self.assertEqual(self.calls, [])

        result = automation.run_action(
            action["id"], {"name": "Hassan"}, handlers=self._handlers()
        )
        self.assertEqual(result["results"][0]["status"], "ok")
        self.assertEqual(self.calls, ["Hello Hassan"])
        self.assertEqual(automation.list_actions()[0]["runs"], 1)

    def test_listener_dispatch_filters_and_cooldown(self):
        automation.create_listener(
            name="Invoice alert",
            event="email_received",
            filters={"subject_contains": "invoice"},
            steps=[{"op": "notify", "text": "Invoice from {sender}"}],
            cooldown_seconds=3600,
        )

        miss = automation.dispatch(
            "email_received",
            {"subject": "Lunch plans", "sender": "friend@example.com"},
            handlers=self._handlers(),
        )
        self.assertEqual(miss["count"], 0)

        hit = automation.dispatch(
            "email_received",
            {"subject": "Invoice 1042", "sender": "billing@acme.com"},
            handlers=self._handlers(),
        )
        self.assertEqual(hit["count"], 1)
        self.assertEqual(self.calls, ["Invoice from billing@acme.com"])

        repeat = automation.dispatch(
            "email_received",
            {"subject": "Invoice 1043", "sender": "billing@acme.com"},
            handlers=self._handlers(),
        )
        self.assertEqual(repeat["count"], 0)
        self.assertEqual(len(self.calls), 1)

    def test_validation_and_delete(self):
        with self.assertRaises(ValueError):
            automation.create_action(name="Bad", steps=[{"op": "delete_everything"}])
        with self.assertRaises(ValueError):
            automation.create_action(name="", steps=[{"op": "notify"}])
        with self.assertRaises(ValueError):
            automation.create_listener(
                name="Bad event", event="moon_landed",
                filters={"x": 1}, steps=[{"op": "notify"}],
            )

        action = automation.create_action(
            name="Temp", steps=[{"op": "notify", "text": "hi"}]
        )
        self.assertTrue(automation.delete_action(action["id"]))
        self.assertFalse(automation.delete_action(action["id"]))

        listener = automation.create_listener(
            name="Temp listener", event="file_created", filters={"name_contains": "x"},
            steps=[{"op": "notify", "text": "f"}],
        )
        self.assertTrue(automation.set_listener_enabled(listener["id"], False))
        disabled = automation.dispatch(
            "file_created", {"name": "x.txt"}, handlers=self._handlers()
        )
        self.assertEqual(disabled["count"], 0)
        self.assertTrue(automation.delete_listener(listener["id"]))


class TestResearchPack(unittest.TestCase):

    def test_plan_default_angles(self):
        plan = research_pack.plan("quantum computing")
        self.assertEqual(plan["topic"], "quantum computing")
        self.assertEqual(len(plan["angles"]), 4)
        self.assertTrue(all("quantum computing" in angle["question"]
                            for angle in plan["angles"]))
        self.assertEqual(plan["workflow"][-1], "audit_report")
        self.assertIn("report_writer", plan["roles"])

    def test_plan_custom_angles_and_limits(self):
        plan = research_pack.plan(
            "market entry", subtopics=["pricing", "regulation", "channels"],
            max_researchers=2,
        )
        self.assertEqual(len(plan["angles"]), 2)
        self.assertEqual(plan["angles"][0]["question"], "pricing")
        with self.assertRaises(ValueError):
            research_pack.plan("")
        with self.assertRaises(ValueError):
            research_pack.plan("x", subtopics=[])

    def test_directives_and_team(self):
        directive = research_pack.directive("researcher")
        self.assertIn("Principal Investigator", directive)
        self.assertIn("publication date", directive)
        with self.assertRaises(ValueError):
            research_pack.directive("intern")

        team = research_pack.team_definition()
        self.assertEqual(set(team), {"lead", "researcher", "data_analyst", "report_writer"})
        self.assertTrue(team["lead"]["directive"].startswith("ROLE"))

    def test_audit_good_report(self):
        body = (
            "# Quantum Outlook\n\n"
            "## Bottom Line\n"
            "Adoption is accelerating across hardware and software.\n\n"
            "## Findings\n"
            "- Hardware fidelity improved materially in the last cycle "
            "(https://example.org/report-a).\n"
            "- Private funding increased across the same period "
            "(https://example.org/report-b).\n\n"
            "## Implications\n"
            "Buyers should budget for pilot deployments this year while "
            "requiring published fidelity and cost benchmarks from vendors "
            "before committing to multi-year contracts.\n\n"
            "## Sources\n"
            "- https://example.org/report-a (2026-05-01)\n"
            "- https://example.org/report-b (2026-06-14)\n"
        )
        result = research_pack.audit_report(body)
        self.assertTrue(result["ok"], result["issues"])
        self.assertEqual(result["source_count"], 2)

    def test_audit_flags_problems(self):
        result = research_pack.audit_report("TODO: lorem ipsum report")
        self.assertFalse(result["ok"])
        joined = " ".join(result["issues"])
        self.assertIn("shorter", joined)
        self.assertIn("sources", joined)
        self.assertIn("bottom-line", joined)
        self.assertIn("placeholders", joined)


if __name__ == "__main__":
    unittest.main(verbosity=2)
