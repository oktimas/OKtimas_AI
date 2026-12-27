"""Trust Engine tests — AgentGuard (agentguard kernel port) governance.

Offline, deterministic, isolated temp DB. Tamper-evidence bhi test hota
hai (hash-chain break detect). No network.
"""
import os
import sys
import tempfile
import unittest
import sqlite3

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from brain.trust_engine import (TrustEngine, LEVEL_MAX_TIER)  # noqa: E402


def _fresh():
    return TrustEngine(db_path=os.path.join(
        tempfile.gettempdir(), "okt_trust_test_%d.db" % (
            int(__import__("time").time() * 1000) % 10_000_000)))


class TrustLadderTests(unittest.TestCase):
    def setUp(self):
        self.e = _fresh()

    def test_new_agent_trusted_and_allowed(self):
        self.assertEqual(self.e.get_trust_level("a1"), "TRUSTED")
        self.assertTrue(self.e.is_allowed("a1"))

    def test_penalty_ladder_exact(self):
        self.assertEqual(self.e.apply_penalty("a1", "spam"),
                         {"new_points": 20, "new_level": "LIMITED"})
        self.assertEqual(self.e.apply_penalty("a1", "abuse"),
                         {"new_points": 50, "new_level": "OBSERVED"})
        self.assertEqual(self.e.get_trust_level("a1"), "OBSERVED")

    def test_cap_100_revoked(self):
        self.e.apply_penalty("a1", "hate_speech")    # 60 SUSPICIOUS
        res = self.e.apply_penalty("a1", "hate_speech")  # 120 -> 100 cap
        self.assertEqual((res["new_points"], res["new_level"]),
                         (100, "REVOKED"))
        self.assertFalse(self.e.is_allowed("a1"))

    def test_unknown_violation_default_20(self):
        res = self.e.apply_penalty("a1", "totally_unknown_thing")
        self.assertEqual((res["new_points"], res["new_level"]),
                         (20, "LIMITED"))

    def test_recovery_minus_15(self):
        self.e.apply_penalty("a1", "spam")            # 20
        res = self.e.upgrade_trust("a1", reason="good_batch")
        self.assertEqual((res["new_points"], res["new_level"]),
                         (5, "TRUSTED"))

    def test_recovery_no_negative_floor(self):
        res = self.e.upgrade_trust("a2")
        self.assertEqual(res["new_points"], 0)


class GateTests(unittest.TestCase):
    def setUp(self):
        self.e = _fresh()

    def test_gate_tier_mapping(self):
        self.assertTrue(self.e.gate("g1", 3)[0])      # TRUSTED all
        self.e.apply_penalty("g1", "spam")            # LIMITED
        self.assertTrue(self.e.gate("g1", 2)[0])
        self.assertFalse(self.e.gate("g1", 3)[0])
        self.e.apply_penalty("g1", "abuse")           # 50 OBSERVED
        self.assertTrue(self.e.gate("g1", 1)[0])
        ok, why = self.e.gate("g1", 2)
        self.assertFalse(ok)
        self.assertIn("OBSERVED", why)

    def test_suspicious_blocks_everything(self):
        self.e.apply_penalty("g2", "hate_speech")     # 60 SUSPICIOUS
        ok, why = self.e.gate("g2", 1)
        self.assertFalse(ok)
        self.assertIn("SUSPICIOUS", why)

    def test_revoke_hard_block(self):
        self.e.revoke("g3", reason="critical")
        self.assertEqual(self.e.get_trust_level("g3"), "REVOKED")
        self.assertFalse(self.e.is_allowed("g3"))
        self.assertFalse(self.e.gate("g3", 0)[0])

    def test_level_max_tier_table(self):
        self.assertEqual(LEVEL_MAX_TIER["TRUSTED"], 3)
        self.assertEqual(LEVEL_MAX_TIER["REVOKED"], 0)


class AppealAuditTests(unittest.TestCase):
    def setUp(self):
        self.e = _fresh()

    def test_appeal_submit_and_decide_approve(self):
        self.e.apply_penalty("ap1", "abuse")           # 30
        res = self.e.submit_appeal("ap1", "false positive", "logs")
        self.assertEqual(res["status"], "appeal_submitted")
        self.assertEqual(
            self.e.get_trust_score("ap1")["appeal_status"], "pending")
        out = self.e.decide_appeal("ap1", approve=True,
                                   review_note="review ho gaya")
        self.assertEqual(out["appeal_status"], "resolved_approved")
        self.assertEqual(out["new_points"], 0)         # 30-30 relief
        self.assertEqual(out["new_level"], "TRUSTED")

    def test_appeal_deny_keeps_points(self):
        self.e.apply_penalty("ap2", "abuse")           # 30
        self.e.submit_appeal("ap2", "galti nahi thi", "screenshot")
        out = self.e.decide_appeal("ap2", approve=False,
                                   review_note="nahi")
        self.assertEqual((out["appeal_status"], out["new_points"]),
                         ("resolved_denied", 30))

    def test_history_includes_recovery_and_appeal_rows(self):
        self.e.apply_penalty("h1", "spam")             # 20
        self.e.upgrade_trust("h1", reason="r")         # -15
        self.e.submit_appeal("h1", "x", "y")
        hist = self.e.get_history("h1")
        types = [h["type"] for h in hist]
        for expected in ("spam", "trust_recovery", "appeal_submitted"):
            self.assertIn(expected, types)
        pts = [h["points"] for h in hist if h["type"] == "trust_recovery"]
        self.assertEqual(pts, [-15])

    def test_verify_chain_passes_and_catches_tamper(self):
        for i in range(3):
            self.e.apply_penalty("t1", "spam")         # 3 chain rows
        ok, problems = self.e.verify_chain("t1")
        self.assertTrue(ok, problems)
        # direct DB tamper — spam row ki points badal do (first row)
        with sqlite3.connect(self.e.db_path) as conn:
            conn.execute(
                "UPDATE violations SET points=999 "
                "WHERE violation_type='spam'")
        ok, problems = self.e.verify_chain("t1")
        self.assertFalse(ok, "tamper pakda jana chahiye")
        self.assertTrue(any("tamper" in p for p in problems))

    def test_list_agents_desc(self):
        self.e.apply_penalty("lo", "spam")             # 20
        self.e.apply_penalty("hi", "abuse")            # 30
        lst = self.e.list_agents()
        pts = [a["points"] for a in lst if a["user_id"] in ("lo", "hi")]
        self.assertEqual(pts, [30, 20], "highest points pehle")


if __name__ == "__main__":
    unittest.main(verbosity=2)


class UpstreamParityTests(unittest.TestCase):
    """Hassan's command 'everything should be added' — programmatic proof:
    every *public* API of upstream agentguard-kernel should also be
    present in the OKTIMAS port."""

    def setUp(self):
        self.e = _fresh()

    def test_upstream_methods_present(self):
        for api in ("get_trust_level", "get_trust_score", "apply_penalty",
                    "upgrade_trust", "is_allowed", "revoke",
                    "submit_appeal", "get_history", "list_agents",
                    "_init_db", "_create_user", "_points_to_level"):
            self.assertTrue(callable(getattr(self.e, api, None)),
                            f"upstream API missing: {api}")

    def test_upstream_penalty_keys_all_present(self):
        for k in ("spam", "multiple_flags", "abuse", "high_risk_activity",
                  "unauthorized_access", "drug_listing",
                  "fake_verification", "hate_speech"):
            self.assertIn(k, TrustEngine.PENALTIES)

    def test_upstream_thresholds_exact(self):
        self.assertEqual(
            TrustEngine.THRESHOLDS,
            {"TRUSTED": 0, "LIMITED": 20, "OBSERVED": 40,
             "SUSPICIOUS": 60, "QUARANTINED": 80, "REVOKED": 100})
        self.assertEqual(len(TrustEngine.LEVELS), 6)

    def test_package_metadata_parity(self):
        import brain.trust_engine as m
        self.assertTrue(m.__version__.startswith("0.1.0"))
        self.assertEqual(m.__license__, "MIT")
        self.assertIn("agentguard", m.__upstream__)
        self.assertIn("TrustEngine", m.__all__)
