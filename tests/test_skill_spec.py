# -*- coding: utf-8 -*-
"""Skill Spec tests — contract validation, registry, permissions, call."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import skill_spec as ss  # noqa: E402


def _valid_spec(**over):
    spec = dict(ss.EXAMPLE_SPEC)
    spec.update(over)
    return spec


class SkillSpecTests(unittest.TestCase):
    def setUp(self):
        fd, self.path = tempfile.mkstemp(prefix="specs_", suffix=".json")
        os.close(fd)
        os.remove(self.path)
        self._old = ss.SPECS_FILE
        ss.SPECS_FILE = self.path

    def tearDown(self):
        ss.SPECS_FILE = self._old
        try:
            if os.path.exists(self.path):
                os.remove(self.path)
        except OSError:
            pass

    def test_example_spec_valid(self):
        ok, errors = ss.validate_spec(ss.EXAMPLE_SPEC)
        self.assertTrue(ok, errors)

    def test_example_spec_registers_and_calls(self):
        r = ss.register_skill(ss.EXAMPLE_SPEC)
        self.assertTrue(r["ok"], r.get("errors"))
        # call: khali note -> error; valid note -> added
        bad = ss.call_skill("example-note-add", {"note": "  "})
        self.assertFalse(bad["ok"])
        tmp_notes = os.path.join(tempfile.mkdtemp(), "example_notes.txt")
        with unittest.mock.patch.object(ss, "BASE_DIR",
                                        os.path.dirname(
                                            os.path.dirname(tmp_notes))):
            good = ss.call_skill("example-note-add", {"note": "salam"})
        self.assertTrue(good["ok"])
        self.assertTrue(good["result"]["added"])

    def test_no_overwrite_by_default(self):
        self.assertTrue(ss.register_skill(ss.EXAMPLE_SPEC)["ok"])
        r = ss.register_skill(ss.EXAMPLE_SPEC)
        self.assertFalse(r["ok"])
        self.assertTrue(ss.register_skill(ss.EXAMPLE_SPEC,
                                          overwrite=True)["ok"])

    def test_invalid_name_rejected(self):
        ok, errors = ss.validate_spec(_valid_spec(name="Bad Name!"))
        self.assertFalse(ok)
        ok, _ = ss.validate_spec(_valid_spec(name="ab"))
        self.assertFalse(ok)

    def test_forbidden_capability_rejected(self):
        ok, errors = ss.validate_spec(_valid_spec(
            name="auto-payment-bot",
            description="Autonomous payment processor for invoices."))
        self.assertFalse(ok)
        self.assertTrue(any("forbidden" in e for e in errors))

    def test_network_plus_forbidden_combo(self):
        ok, errors = ss.validate_spec(_valid_spec(
            name="messenger",
            description="Sends sms messages to anyone automatically."))
        self.assertFalse(ok)

    def test_permission_whitelist(self):
        ok, errors = ss.validate_spec(_valid_spec(
            permissions=["read", "root-access"]))
        self.assertFalse(ok)
        self.assertTrue(any("permission invalid" in e for e in errors))

    def test_missing_tests_docs_rejected(self):
        ok, errors = ss.validate_spec(_valid_spec(
            tests_path="", docs_path=""))
        self.assertFalse(ok)
        ok, errors = ss.validate_spec(_valid_spec(
            tests_path="tests/nope_missing.py"))
        self.assertFalse(ok)

    def test_schema_checks(self):
        ok, errors = ss.validate_spec(_valid_spec(
            input_schema={"type": "string"}))
        self.assertFalse(ok)
        ok, errors = ss.validate_spec(_valid_spec(
            input_schema={"type": "object",
                          "properties": {"x": {"type": "int"}},
                          "required": ["missing"]}))
        self.assertFalse(ok)

    def test_call_validation(self):
        self.assertTrue(ss.register_skill(ss.EXAMPLE_SPEC)["ok"])
        # required missing
        r = ss.call_skill("example-note-add", {})
        self.assertIn("required", r["error"])
        # unknown param reject
        r = ss.call_skill("example-note-add",
                          {"note": "x", "evil": "1"})
        self.assertIn("unknown param", r["error"])
        # unregistered skill
        r = ss.call_skill("nope-skill", {})
        self.assertIn("registered nahi", r["error"])

    def test_list_skills(self):
        ss.register_skill(ss.EXAMPLE_SPEC)
        names = [s["name"] for s in ss.list_skills()]
        self.assertIn("example-note-add", names)


import unittest.mock  # noqa: E402  (bottom import for patch.object use)

if __name__ == "__main__":
    unittest.main()
