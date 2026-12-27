"""Real integrations + success tracker tests — approval-gated, secret-safe."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import real_integrations as R


class RealIntegrationsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.state = str(Path(self.tmp.name) / "state.json")
        p = patch.dict(os.environ, {"OKTIMAS_REALINT_STATE": self.state})
        p.start()
        self.addCleanup(p.stop)

    def test_check_stats(self):
        self.assertIn("REAL INTEGRATIONS", R.check_view())
        g = R.stats()
        # 9 real credential-gated services (slack added to brain/real_integrations.py).
        self.assertEqual(g["services"], 9)
        self.assertEqual(g["version"], "1.0.0-oktimas-port")

    def test_mask_never_exposes_secret(self):
        self.assertEqual(R.mask("sk-abcdef123456"), "sk-a…")
        self.assertEqual(R.mask("abc"), "…")
        self.assertEqual(R.mask(""), "")

    def test_credential_report(self):
        with patch.dict(os.environ, {"GITHUB_TOKEN": "ghp_SECRETVALUE"}):
            rep = R.credential_report()
        self.assertTrue(rep["github"]["set"])
        self.assertEqual(rep["github"]["preview"], "ghp_…")
        self.assertNotIn("SECRETVALUE", json.dumps(rep))
        self.assertFalse(rep["stripe"]["set"])

    def test_service_status_modes(self):
        with patch.dict(os.environ, {"GITHUB_TOKEN": ""}):
            s = R.service_status("github")
            self.assertEqual(s["mode"], "DRY-RUN ONLY")
        with patch.dict(os.environ, {"GITHUB_TOKEN": "ghp_x"}):
            s = R.service_status("github")
            self.assertEqual(s["mode"], "CREDENTIAL-READY")
        self.assertFalse(R.service_status("bogus")["ok"])

    def test_arm_gate(self):
        with patch.dict(os.environ, {"OKTIMAS_LIVE_ACTION": "0"}):
            r = R.arm("github", "yes")
            self.assertFalse(r["ok"])
        with patch.dict(os.environ, {"OKTIMAS_LIVE_ACTION": "1",
                                     "GITHUB_TOKEN": "ghp_x"}):
            r = R.arm("github", "no")
            self.assertTrue(r.get("dry_run"))
            r = R.arm("github", "yes")
            self.assertTrue(r["ok"])
            self.assertTrue(load_armed())

    def test_dry_action_never_executes(self):
        r = R.dry_action("stripe", "charge", {"amount": 100})
        self.assertTrue(r["ok"])
        self.assertFalse(r["will_execute"])
        self.assertIn("prepared only", r["reason"])
        self.assertEqual(R.stats()["prepared_calls"], 1)

    def test_outcomes(self):
        R.outcome_add("task-a", True, 0.2)
        R.outcome_add("task-a", False, 0.4)
        R.outcome_add("task-b", True, 0.1)
        s = R.outcome_summary()
        self.assertEqual(s["n"], 3)
        self.assertEqual(s["success_rate"], 0.6667)
        self.assertIn("task-a", s["per_task"])
        self.assertFalse(R.outcome_summary("missing")["ok"])
        self.assertFalse(R.outcome_add("", True)["ok"])

    def test_recent_trend_and_alerts(self):
        for i in range(40):
            R.outcome_add("task-t", i < 20)
        a = R.alerts()
        self.assertTrue(any(x["level"] == "WARN" for x in a))
        self.assertTrue(any("credential not set" in x["msg"] for x in a))

    def test_tool_bridge(self):
        self.assertIn("REAL INTEGRATIONS", R.tool_realint("check"))
        self.assertIn("github", R.tool_realint("creds"))
        self.assertIn("DRY-RUN ONLY", R.tool_realint("status", text="stripe"))
        self.assertIn("will_execute", R.tool_realint(
            "dry", text="github", payload='{"repo":"x"}', name="create_issue"))
        self.assertIn("success_rate", R.tool_realint("outcomes"))
        self.assertTrue(R.tool_realint("bogus").startswith("❌"))

    def test_never_raises(self):
        for op in ("check", "stats", "creds", "status", "dry", "arm",
                   "outcomes", "alerts"):
            with self.subTest(op=op):
                out = R.tool_realint(op, text="github", payload="{}")
                self.assertIsInstance(out, str)
                self.assertTrue(out)

    def test_command_dispatch(self):
        self.assertIsNone(R.handle_realint_command("other cmd"))
        self.assertIn("REAL INTEGRATIONS", R.handle_realint_command("realint"))
        self.assertIn("github", R.handle_realint_command("realint creds"))
        self.assertIn("success_rate", R.handle_realint_command("realint outcomes"))


def load_armed() -> bool:
    return bool(json.loads(Path(os.environ["OKTIMAS_REALINT_STATE"]).read_text(
        encoding="utf-8"))["armed"])


if __name__ == "__main__":
    unittest.main()
