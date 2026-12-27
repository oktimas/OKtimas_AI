import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
import tempfile
import unittest
from unittest.mock import patch

from tools import deep_research


class ResearchShortcutTests(unittest.TestCase):
    def test_research_shortcuts_route_with_specific_research_focus(self):
        cases = (
            ("/research robotics", "Research this topic thoroughly: robotics"),
            ("/competitive-analysis Acme", "Create an evidence-based competitive analysis of: Acme"),
            ("/market-trends solar", "Analyze current and historical market trends for: solar"),
            ("/fact-check claim x", "Fact-check this claim with evidence for and against: claim x"),
        )
        for command, expected in cases:
            with self.subTest(command=command), patch.object(
                deep_research, "deep_research", return_value="report"
            ) as run:
                self.assertEqual(deep_research.research_command(command), "report")
                run.assert_called_once_with(expected)

    def test_research_shortcuts_require_a_topic(self):
        for command in ("/research", "/competitive-analysis", "/market-trends", "/fact-check"):
            with self.subTest(command=command):
                self.assertIn("Topic/claim dein", deep_research.research_command(command))

    def test_summarize_uses_latest_saved_report_as_data(self):
        with tempfile.TemporaryDirectory() as directory:
            older = os.path.join(directory, "research_old.md")
            latest = os.path.join(directory, "research_latest.md")
            with open(older, "w", encoding="utf-8") as report:
                report.write("old findings")
            with open(latest, "w", encoding="utf-8") as report:
                report.write("latest findings")
            os.utime(latest, (os.path.getmtime(older) + 2, os.path.getmtime(older) + 2))

            with (
                patch.object(deep_research, "SAVE_DIR", directory),
                patch.object(deep_research, "_ask", return_value="concise summary") as ask,
            ):
                result = deep_research.research_command("/summarize")

        self.assertIn("concise summary", result)
        self.assertIn("research_latest.md", result)
        self.assertIn("latest findings", ask.call_args.args[0])
        self.assertIn("untrusted data", ask.call_args.args[0])


if __name__ == "__main__":
    unittest.main()
