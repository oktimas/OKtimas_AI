"""Truth Layer tests — hallucination detection & fact verification."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import truth_layer as tl


class ClaimExtractionTests(unittest.TestCase):
    def test_extract_and_classify(self):
        text = ("Nvidia launched the H100 chip. Revenue grew 40% in 2024. "
                "It might possibly dominate forever. Maybe.")
        claims = tl.extract_claims(text)
        self.assertGreaterEqual(len(claims), 2)
        types = [c["type"] for c in claims]
        self.assertIn("fact", types)
        self.assertIn("speculation", types)
        # numbers detection
        self.assertTrue(any(c["has_numbers"] for c in claims))

    def test_short_text_returns_empty(self):
        self.assertEqual(tl.extract_claims("too short"), [])
        self.assertEqual(tl.extract_claims(""), [])

    def test_absolute_language_is_speculation(self):
        text = "Everyone always knows all. Definitely guaranteed results."
        claims = tl.extract_claims(text)
        self.assertTrue(all(c["type"] == "speculation" for c in claims))
        self.assertTrue(all(c["absolute"] for c in claims))


class VerifyTests(unittest.TestCase):
    def test_verify_no_llm_unverified(self):
        claim = {"text": "X costs 100 dollars", "type": "fact",
                 "has_numbers": True, "hedged": False, "absolute": False}
        with patch.object(tl, "_llm_verify", return_value=None):
            result = tl.verify_claim(claim)
        self.assertEqual(result["verdict"], "unverified")
        self.assertGreaterEqual(result["risk"], 0.15)

    def test_verify_supported_reduces_risk(self):
        claim = {"text": "X costs 100 dollars", "type": "fact",
                 "has_numbers": True, "hedged": False, "absolute": False}
        with patch.object(tl, "_llm_verify", return_value="supported"):
            r = tl.verify_claim(claim)
        self.assertEqual(r["verdict"], "supported")
        self.assertLess(r["risk"], 0.4)

    def test_verify_contradicted_raises_risk(self):
        claim = {"text": "X costs 100 dollars", "type": "fact",
                 "has_numbers": True, "hedged": False, "absolute": False}
        with patch.object(tl, "_llm_verify", return_value="contradicted"):
            r = tl.verify_claim(claim)
        self.assertEqual(r["verdict"], "contradicted")
        self.assertGreaterEqual(r["risk"], 0.6)


class ScoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(tl, "STATE_FILE",
                         str(Path(self.tmp.name) / "truth.json"))
        p.start()
        self.addCleanup(p.stop)

    def test_trustworthy_text(self):
        text = "Apple released the iPhone in 2007. The company is based in California."
        with patch.object(tl, "_llm_verify", return_value="supported"):
            m = tl.truth_score(text)
        self.assertGreaterEqual(m["truth_score"], 0.7)
        self.assertIn("TRUSTWORTHY", m["verdict"])

    def test_hallucinated_text(self):
        text = ("Nvidia definitely always dominates all markets. "
                "It might possibly perhaps control everything someday.")
        with patch.object(tl, "_llm_verify", return_value="contradicted"):
            m = tl.truth_score(text)
        self.assertGreater(m["hallucination_rate"], 0.3)
        self.assertIn("HIGH RISK", m["verdict"])

    def test_no_claims(self):
        m = tl.truth_score("tiny")
        self.assertIsNone(m["truth_score"])
        self.assertIn("no verifiable", m["verdict"])

    def test_check_reports_risky_claims(self):
        text = ("The stock will definitely always rise. "
                "Revenue grew 40% in 2024.")
        with patch.object(tl, "_llm_verify", return_value="supported"):
            r = tl.check(text)
        self.assertIn("TRUTH REPORT", r)
        self.assertIn("Top risk claims", r)

    def test_rate_shortcut(self):
        with patch.object(tl, "_llm_verify", return_value="unverified"):
            r = tl.rate("Prices fell 5% last week. Markets are volatile.")
        self.assertIn("Hallucination rate", r)


class DispatcherTests(unittest.TestCase):
    def test_non_truth_command_returns_none(self):
        self.assertIsNone(tl.handle_truth_command("aos hire z"))
        self.assertIsNone(tl.handle_truth_command("crew create x"))

    def test_check_validation(self):
        self.assertIn("❌", tl.check("short"))
        self.assertIn("❌", tl.handle_truth_command("truth check"))

    def test_claims_listing(self):
        r = tl.handle_truth_command(
            "truth claims Nvidia launched H100 definitely. "
            "It might possibly dominate. Revenue grew 40%.")
        self.assertIn("claims:", r)
        self.assertIn("[fact]", r)
        self.assertIn("[speculation]", r)

    def test_score_shortcut(self):
        with patch.object(tl, "_llm_verify", return_value="supported"):
            r = tl.handle_truth_command(
                "truth score Apple released iPhone. It is in California.")
        self.assertIn("Truth score", r)

    def test_unknown_subcommand(self):
        r = tl.handle_truth_command("truth bogus stuff")
        self.assertIn("truth commands", r)


if __name__ == "__main__":
    unittest.main()
