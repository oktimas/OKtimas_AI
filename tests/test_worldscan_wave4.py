"""WorldScan Wave-4 tests — fine-tune datasets, productivity, future-tech."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.ai_lab import (dataset_validate, dataset_split, schedule_event,
                          email_triage, doc_convert, watchtower)


VALID = ('{"messages":[{"role":"system","content":"s"},'
         '{"role":"user","content":"q"}]}')


class DatasetTests(unittest.TestCase):
    def test_validate(self):
        out = dataset_validate(VALID + "\nBAD JSON")
        self.assertIn("1 valid", out)
        self.assertIn("1 invalid", out)

    def test_split(self):
        text = "\n".join(VALID for _ in range(5))
        out = dataset_split(text, 0.8)
        self.assertIn("train 4", out)
        self.assertIn("valid 1", out)


class ScheduleTests(unittest.TestCase):
    def test_save_and_conflict(self):
        day = f"day{int(__import__('time').time()) % 10**6}"
        self.assertIn("✅", schedule_event("alpha", "09:00", 60, day))
        self.assertIn("CONFLICT", schedule_event("beta", "09:30", 30, day))


class TriageTests(unittest.TestCase):
    def test_lanes(self):
        out = email_triage([
            {"subject": "URGENT deadline today", "from": "boss@x.com"},
            {"subject": "Weekly newsletter", "from": "news@x.com"},
            {"subject": "anything", "from": "noreply@y.com"},
        ])
        self.assertIn("URGENT", out)
        self.assertIn("INFO", out)
        self.assertIn("NOISE", out)


class ConvertTests(unittest.TestCase):
    def test_outline(self):
        out = doc_convert("# A\n\n# B", "outline")
        self.assertIn("# A", out)

    def test_json(self):
        self.assertIn("blocks", doc_convert("para", "json"))


class WatchtowerTests(unittest.TestCase):
    def test_all(self):
        self.assertIn("WATCHTOWER", watchtower())
        self.assertIn("QUANTUM", watchtower("quantum"))


if __name__ == "__main__":
    unittest.main()
