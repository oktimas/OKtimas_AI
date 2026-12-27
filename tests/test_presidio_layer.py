"""Presidio PII layer tests (repo #14, MIT port).
Offline + deterministic: state/audit tmp mein, zero network.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import presidio_layer as pii


class PiiCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        base = Path(self.tmp.name)
        self._saved = {k: os.environ.get(k) for k in (
            "OKTIMAS_PRESIDIO_STATE",
            "OKTIMAS_PRESIDIO_AUDIT_LOG")}
        os.environ["OKTIMAS_PRESIDIO_STATE"] = str(base / "pii_state.json")
        os.environ["OKTIMAS_PRESIDIO_AUDIT_LOG"] = str(
            base / "pii_audit.jsonl")
        self._ext_saved = dict(pii.EXTERNAL_RECOGNIZERS)
        pii.EXTERNAL_RECOGNIZERS.clear()

    def _restore(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        pii.EXTERNAL_RECOGNIZERS.clear()
        pii.EXTERNAL_RECOGNIZERS.update(self._ext_saved)


class StateTests(PiiCase):
    def test_fresh_state(self):
        s = pii.load_state()
        self.assertEqual(s["version"], 1)
        self.assertEqual(s["recognizers"], {})
        self.assertEqual(s["analyses"], [])
        self.assertEqual(s["anonymizations"], [])

    def test_save_load_roundtrip(self):
        st = pii.new_state()
        st["recognizers"]["r1"] = {"pattern": r"\d+", "entity_type": "NUM",
                                   "ts": "t"}
        pii.save_state(st)
        s = pii.load_state()
        self.assertIn("r1", s["recognizers"])

    def test_bad_state_file(self):
        Path(os.environ["OKTIMAS_PRESIDIO_STATE"]).write_text(
            "[not json", encoding="utf-8")
        s = pii.load_state()
        self.assertEqual(s["version"], 1)


class RedactTests(PiiCase):
    def test_redact_secret(self):
        self.assertNotIn("sk-abcdef123456", pii.redact_text("key sk-abcdef123456"))
        self.assertIn("[SECRET]", pii.redact_text("gsk_abcdefgh1234"))

    def test_redact_email(self):
        self.assertIn("[EMAIL]", pii.redact_text("email test@example.com"))

    def test_redact_phone(self):
        self.assertIn("[PHONE]", pii.redact_text("tel 123-45-6789"))

    def test_redact_card(self):
        self.assertIn("[CARD]", pii.redact_text("card 1234 5678 9012 3456"))

    def test_redact_ssn(self):
        self.assertIn("[SSN]", pii.redact_text("ssn 123 45 6789"))

    def test_redact_long(self):
        self.assertLessEqual(len(pii.redact_text("x" * 3000)), 2005)


class AnalyzeTests(PiiCase):
    def test_analyze_safe(self):
        findings = pii.analyze("salam bhai, kya haal?")
        self.assertEqual(findings, [])

    def test_analyze_email(self):
        findings = pii.analyze("mail me at test@example.com")
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["entity_type"], "EMAIL_ADDRESS")
        self.assertEqual(findings[0]["recognizer"], "email")

    def test_analyze_phone(self):
        findings = pii.analyze("call 123-45-6789")
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["entity_type"], "PHONE_NUMBER")

    def test_analyze_card(self):
        findings = pii.analyze("card 1234 5678 9012 3456")
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["entity_type"], "CREDIT_CARD")

    def test_analyze_ssn(self):
        findings = pii.analyze("ssn 123 45 6789")
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["entity_type"], "SSN")

    def test_analyze_secret(self):
        findings = pii.analyze("key sk-abcdef123456 here")
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["entity_type"], "SECRET")

    def test_analyze_multiple(self):
        findings = pii.analyze("test@example.com call 123-45-6789")
        self.assertEqual(len(findings), 2)
        types = {f["entity_type"] for f in findings}
        self.assertEqual(types, {"EMAIL_ADDRESS", "PHONE_NUMBER"})

    def test_analyze_no_overlap(self):
        # email contains @, phone doesn't overlap with email
        findings = pii.analyze("test@example.com")
        self.assertEqual(len(findings), 1)


class AnonymizeTests(PiiCase):
    def test_anonymize_redact(self):
        result = pii.anonymize("mail me at test@example.com", "redact")
        self.assertIn("[EMAIL_ADDRESS]", result)
        self.assertNotIn("test@example.com", result)

    def test_anonymize_replace(self):
        result = pii.anonymize("mail me at test@example.com", "replace")
        self.assertIn("<EMAIL_ADDRESS>", result)

    def test_anonymize_mask(self):
        result = pii.anonymize("mail me at test@example.com", "mask")
        self.assertNotIn("test@example.com", result)
        self.assertIn("*", result)

    def test_anonymize_hash(self):
        result = pii.anonymize("mail me at test@example.com", "hash")
        self.assertNotIn("test@example.com", result)
        self.assertIn("#", result)

    def test_anonymize_safe_text(self):
        result = pii.anonymize("hello world", "redact")
        self.assertEqual(result, "hello world")

    def test_anonymize_bad_strategy(self):
        result = pii.anonymize("test@example.com", "bogus")
        # falls back to redact
        self.assertIn("[EMAIL_ADDRESS]", result)


class RecognizerTests(PiiCase):
    def test_register_recognizer(self):
        pii.register_recognizer("order_id", r"ORD-\d+", "ORDER_ID")
        self.assertIn("order_id", pii.EXTERNAL_RECOGNIZERS)

    def test_register_bad_pattern(self):
        with self.assertRaises(pii.PIIError) as ctx:
            pii.register_recognizer("bad", "[invalid", "TYPE")
        self.assertEqual(ctx.exception.code, "bad_pattern")

    def test_external_recognizer_used(self):
        pii.register_recognizer("order_id", r"ORD-\d+", "ORDER_ID")
        findings = pii.analyze("my order is ORD-12345")
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["entity_type"], "ORDER_ID")
        self.assertEqual(findings[0]["recognizer"], "order_id")


class ToolTests(PiiCase):
    def test_check_op(self):
        self.assertIn("PRESIDIO PII LAYER", pii.tool_presidio(op="check"))

    def test_version_op(self):
        self.assertIn("v1.0.0", pii.tool_presidio(op="version"))

    def test_recognizers_op(self):
        out = pii.tool_presidio(op="recognizers")
        self.assertIn("email", out)
        self.assertIn("phone", out)
        self.assertIn("secret", out)

    def test_recognize_flow(self):
        out = pii.tool_presidio(op="recognize_add", name="ord",
                                pattern=r"ORD-\d+", entity_type="ORDER_ID")
        self.assertIn("✅", out)
        out = pii.tool_presidio(op="recognizers")
        self.assertIn("ord", out)
        out = pii.tool_presidio(op="recognize_show", name="ord")
        self.assertIn("ORDER_ID", out)
        out = pii.tool_presidio(op="recognize_remove", name="ord")
        self.assertIn("removed", out)
        self.assertIn("❌", pii.tool_presidio(op="recognize_show", name="ord"))

    def test_analyze_op(self):
        out = pii.tool_presidio(op="analyze", text="test@example.com")
        self.assertIn("EMAIL_ADDRESS", out)
        self.assertIn("1 PII", out)

    def test_analyze_op_no_pii(self):
        out = pii.tool_presidio(op="analyze", text="hello world")
        self.assertIn("0 PII", out)

    def test_anonymize_op(self):
        out = pii.tool_presidio(op="anonymize", text="test@example.com")
        self.assertIn("[EMAIL_ADDRESS]", out)
        self.assertNotIn("test@example.com", out)

    def test_anonymize_op_with_strategy(self):
        out = pii.tool_presidio(op="anonymize",
                                text="test@example.com hash")
        self.assertNotIn("test@example.com", out)

    def test_never_raises(self):
        for kw in ({"op": "recognize_show", "name": "ghost"},
                   {"op": "recognize_remove", "name": "ghost"},
                   {"op": "analyze", "text": ""},
                   {"op": "anonymize", "text": ""}):
            out = pii.tool_presidio(**kw)
            self.assertIn("❌", out)

    def test_audit_rows(self):
        pii.tool_presidio(op="analyze", text="test@example.com")
        rows = Path(os.environ["OKTIMAS_PRESIDIO_AUDIT_LOG"]).read_text(
            encoding="utf-8").splitlines()
        self.assertGreaterEqual(len(rows), 1)
        self.assertEqual(json.loads(rows[-1])["tool"], "presidio")


class DispatcherTests(PiiCase):
    def test_non_prefix(self):
        self.assertIsNone(pii.handle_presidio_command("langfuse check"))
        self.assertIsNone(pii.handle_presidio_command("promptfoo check"))

    def test_presidio_route(self):
        self.assertIn("PRESIDIO PII LAYER",
                      pii.handle_presidio_command("presidio"))

    def test_pii_alias(self):
        self.assertIn("PRESIDIO PII LAYER",
                      pii.handle_presidio_command("pii check"))

    def test_recognizer_routes(self):
        self.assertIn("recognizers", pii.handle_presidio_command(
            "presidio recognizers"))
        self.assertIn("✅", pii.handle_presidio_command(
            "presidio recognize add ord ORD-\\d+ ORDER_ID"))
        self.assertIn("ord",
                      pii.handle_presidio_command("presidio recognizers"))
        self.assertIn("removed", pii.handle_presidio_command(
            "presidio recognize remove ord"))

    def test_analyze_route(self):
        self.assertIn("PII", pii.handle_presidio_command(
            "presidio analyze test@example.com"))

    def test_anonymize_route(self):
        out = pii.handle_presidio_command("presidio anonymize test@example.com")
        self.assertIn("ANONYMIZE", out)
        self.assertNotIn("test@example.com", out)

    def test_anonymize_route_strategy(self):
        out = pii.handle_presidio_command(
            "presidio anonymize test@example.com mask")
        self.assertIn("ANONYMIZE", out)
        self.assertIn("*", out)

    def test_stats_route(self):
        self.assertIn("recognizers", pii.handle_presidio_command("presidio stats"))

    def test_report_route(self):
        self.assertIn("khaali", pii.handle_presidio_command("presidio report"))

    def test_clean_route(self):
        self.assertIn("DRY-RUN", pii.handle_presidio_command("presidio clean"))

    def test_unknown_sub(self):
        self.assertIn("presidio ops", pii.handle_presidio_command("presidio bogus"))


if __name__ == "__main__":
    unittest.main()
