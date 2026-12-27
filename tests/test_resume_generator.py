import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
import tempfile
import unittest
from unittest.mock import patch

from tools import resume_generator


class ResumeGeneratorTests(unittest.TestCase):
    def test_creates_and_reopens_docx_with_only_provided_resume_facts(self):
        try:
            from docx import Document
        except ImportError:
            self.skipTest("python-docx is not installed")

        with tempfile.TemporaryDirectory() as directory:
            with patch.object(resume_generator, "SAVE_DIR", directory):
                result = resume_generator.create_resume(
                    name="Amina Khan",
                    email="amina@example.com",
                    summary="Junior analyst seeking an entry-level role",
                    experience="Intern, Acme;Prepared weekly sales reports",
                    education="BSc Statistics",
                    skills="Excel;Python",
                )

            self.assertIn("Resume ready and checked", result)
            path = result.split("Resume ready and checked: ", 1)[1].split(" (", 1)[0]
            self.assertTrue(os.path.isfile(path))
            self.assertGreater(os.path.getsize(path), 0)
            text = "\n".join(paragraph.text for paragraph in Document(path).paragraphs)
            for item in (
                "Amina Khan", "amina@example.com",
                "Junior analyst seeking an entry-level role", "Intern, Acme",
                "Prepared weekly sales reports", "BSc Statistics", "Excel", "Python",
            ):
                with self.subTest(item=item):
                    self.assertIn(item, text)
            self.assertNotIn("trillion", text.lower())

    def test_requires_name_and_at_least_one_resume_section(self):
        self.assertIn("naam zaroori hai", resume_generator.create_resume(summary="Has info"))
        self.assertIn("kam az kam ek detail", resume_generator.create_resume(name="Amina"))

    def test_command_help_and_field_count_validation(self):
        self.assertIn("Format: resume create", resume_generator.resume_command("resume create"))
        too_many = "resume create | " + " | ".join(["value"] * 10)
        self.assertIn("maximum 9 fields", resume_generator.resume_command(too_many))
        self.assertIsNone(resume_generator.resume_command("resume status"))


if __name__ == "__main__":
    unittest.main()
