# -*- coding: utf-8 -*-
"""LLM health ledger auto-revive tests (2026-12-06, MVP limitation #6 fix):
score-0 provider DEAD_TTL ke baad probation try milta hai; fail par TTL
re-arm; success par zinda. Saath phantom-key bug ka test ('Groq' vs 'GROQ').
Offline: health file temp dir mein, koi network call nahi."""
import os
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import universal_llm as ul  # noqa: E402


class _TempHealthTest(unittest.TestCase):
    """Har test apni temp health file par — asli ledger ko touch nahi."""

    def setUp(self):
        self._tmp = tempfile.mkdtemp(prefix="llmhealth_")
        self._old_hf = ul.UniversalLLM._HEALTH_FILE
        self._old_cf = ul.UniversalLLM._CACHE_FILE
        ul.UniversalLLM._HEALTH_FILE = os.path.join(self._tmp, "health.json")
        ul.UniversalLLM._CACHE_FILE = os.path.join(self._tmp, "cache.json")
        self.llm = ul.UniversalLLM()

    def tearDown(self):
        ul.UniversalLLM._HEALTH_FILE = self._old_hf
        ul.UniversalLLM._CACHE_FILE = self._old_cf

    def _dead_since(self, hours_ago):
        ts = (datetime.now() - timedelta(hours=hours_ago)).isoformat(
            timespec="seconds")
        self.llm._health["GROQ"] = {"success": 10, "fail": 1, "score": 0.0,
                                    "last_ok": ts, "last_fail": ts,
                                    "dead_ts": ts}
        return ts

    def test_dead_provider_skipped_before_ttl(self):
        """TTL ke andar score-0 provider skip hi hota hai (koi probe nahi)."""
        self._dead_since(hours_ago=1)
        self.assertFalse(self.llm._dead_expired("GROQ"))
        self.assertEqual(self.llm._health["GROQ"]["score"], 0.0)

    def test_dead_provider_probated_after_ttl(self):
        """TTL (6h) khatam — probation score milta hai, try hota hai."""
        self._dead_since(hours_ago=7)
        self.assertTrue(self.llm._dead_expired("GROQ"))
        self.assertEqual(self.llm._health["GROQ"]["score"],
                         ul.UniversalLLM._REVIVE_SCORE)
        # save bhi hua
        with open(ul.UniversalLLM._HEALTH_FILE, encoding="utf-8") as f:
            import json
            self.assertEqual(json.load(f)["GROQ"]["score"],
                             ul.UniversalLLM._REVIVE_SCORE)

    def test_record_fail_at_zero_rearms_ttl(self):
        """Probation fail → score wapis 0 → dead_ts re-arm (dobara 6h)."""
        self._dead_since(hours_ago=7)
        self.llm._dead_expired("GROQ")  # probated → 0.25
        self.llm._record("GROQ", success=False)  # 0.25-0.25 = 0.0
        h = self.llm._health["GROQ"]
        self.assertEqual(h["score"], 0.0)
        self.assertIn("dead_ts", h)
        # abhi ke dead_ts ke sath TTL dobara poora — koi aur probation
        self.assertFalse(self.llm._dead_expired("GROQ"))

    def test_record_success_revives(self):
        """Probation success → score upar, dead note hata."""
        self._dead_since(hours_ago=7)
        self.llm._dead_expired("GROQ")
        self.llm._record("GROQ", success=True)
        h = self.llm._health["GROQ"]
        self.assertNotIn("dead_ts", h)
        self.assertGreater(h["score"], 0.0)
        # aur ab koi probation zaroori nahi
        self.assertFalse(self.llm._dead_expired("GROQ"))

    def test_canon_collapses_case_variants(self):
        """'Groq'/'groq' ledger mein GROQ hi banta hai — phantom entries
        ('Groq' 0.0 + 'GROQ' 1.0 dono) ka bug khatam."""
        with mock.patch.object(ul.key_manager, "keys", {"GROQ": ["k"]}):
            self.assertEqual(ul.UniversalLLM._canon("Groq"), "GROQ")
            self.assertEqual(ul.UniversalLLM._canon("groq"), "GROQ")
            self.assertEqual(ul.UniversalLLM._canon("GROQ"), "GROQ")
        self.llm._mark_dead("Groq")
        self.assertNotIn("Groq", self.llm._health)
        self.assertEqual(self.llm._health["GROQ"]["score"], 0.0)
        self.assertIn("dead_ts", self.llm._health["GROQ"])

    def test_chain_skips_fresh_dead_but_tries_expired(self):
        """_ask_chain: 1h purana dead → bilkul try nahi; 7h purana dead →
        try hota hai (probation). _try_provider mock se network-free.
        Chain GROQ tak limit (dusre providers test ko pollute na karen)."""
        with mock.patch.object(self.llm, "_healthy_order",
                               return_value=["GROQ"]):
            self._dead_since(hours_ago=1)
            with mock.patch.object(ul.UniversalLLM, "_try_provider",
                                   return_value="hi") as tp:
                r = self.llm.ask("sawal?")
                self.assertIsNone(r)  # sab skip — try_provider call hi nahi hua
                tp.assert_not_called()
            self._dead_since(hours_ago=7)
            with mock.patch.object(ul.UniversalLLM, "_try_provider",
                                   return_value="hi") as tp:
                r = self.llm.ask("sawal?")
                self.assertEqual(r, "hi")
                tp.assert_called()

    def test_health_report_shows_revive_countdown(self):
        """DEAD status mein 'h baad retry' countdown dikhta hai."""
        self._dead_since(hours_ago=2)
        rep = self.llm.health_report()
        self.assertIn("GROQ", rep)
        self.assertIn("baad retry", rep)


if __name__ == "__main__":
    unittest.main()
