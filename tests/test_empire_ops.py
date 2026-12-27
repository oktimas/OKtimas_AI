"""Empire Ops tests — Phase 6 pillars + Phase 7 paper money ops."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import empire_ops as E


class EmpireOpsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.state = str(Path(self.tmp.name) / "state.json")
        p = patch.dict(os.environ, {"OKTIMAS_EMPIRE_STATE": self.state})
        p.start()
        self.addCleanup(p.stop)

    def test_check_stats(self):
        self.assertIn("EMPIRE OPS", E.check_view())
        g = E.stats()
        self.assertEqual(g["pillars"], 8)
        self.assertEqual(g["mode"], "PAPER / OFFLINE")

    def test_pillars(self):
        p = E.pillar_list()
        self.assertEqual(len(p), 8)
        for key in ("research", "writer", "trading", "outreach",
                    "analytics", "security", "automation", "knowledge"):
            self.assertIn(key, p)

    def test_run_pillar_all(self):
        for name in E.PILLARS:
            with self.subTest(pillar=name):
                r = E.run_pillar(name, "Sample task input for pillar.")
                self.assertTrue(r["ok"])
        self.assertFalse(E.run_pillar("bogus", "x")["ok"])
        self.assertFalse(E.run_pillar("research", "x")["ok"])

    def test_run_pillar_security_detects_secret(self):
        r = E.run_pillar("security", "token sk-abc123")
        self.assertEqual(r["risk"], "HIGH")
        self.assertTrue(r["findings"])

    def test_run_pillar_automation_dry_run(self):
        r = E.run_pillar("automation", "step one\nstep two")
        self.assertEqual(len(r["dry_run"]), 2)
        self.assertIn("step", r["dry_run"][0]["action"])

    def test_price_series(self):
        p = E.price_series(42, 30)
        self.assertEqual(len(p), 30)
        self.assertEqual(p, E.price_series(42, 30))
        self.assertNotEqual(p, E.price_series(43, 30))
        self.assertTrue(all(x >= 1.0 for x in p))

    def test_backtest_all_strategies(self):
        for s in E.STRATEGIES:
            with self.subTest(strategy=s):
                r = E.backtest(s, 42)
                self.assertTrue(r["ok"])
                self.assertEqual(r["mode"], "PAPER — no real orders")
                self.assertIn("return_pct", r)
                self.assertIn("sharpe", r)
                self.assertGreaterEqual(r["max_drawdown_pct"], 0)
        self.assertFalse(E.backtest("bogus")["ok"])

    def test_backtest_saved_to_portfolio(self):
        E.backtest("momentum", 7)
        p = E.portfolio()
        self.assertEqual(p["last_backtest"]["strategy"], "momentum")

    def test_portfolio_reset(self):
        E.backtest("buy_hold")
        p = E.portfolio()
        self.assertEqual(p["cash"], 10000.0)
        r = E.reset_portfolio()
        self.assertTrue(r["ok"])
        self.assertEqual(E.portfolio()["last_backtest"], None)

    def test_ledger(self):
        E.ledger_add("cost", 12.5, "tokens")
        E.ledger_add("revenue", 50.0, "first sale")
        s = E.ledger_summary()
        self.assertEqual(s["entries"], 2)
        self.assertEqual(s["cost"], 12.5)
        self.assertEqual(s["revenue"], 50.0)
        self.assertEqual(s["net"], 37.5)
        self.assertFalse(E.ledger_add("bogus", 1)["ok"])
        self.assertFalse(E.ledger_add("cost", "x")["ok"])

    def test_plan(self):
        r = E.plan("launch with proof and human approval")
        self.assertTrue(r["ok"])
        self.assertEqual(len(r["stages"]), 3)
        self.assertGreater(r["readiness"], 0.3)
        self.assertFalse(E.plan("x")["ok"])

    def test_tool_bridge(self):
        self.assertIn("EMPIRE OPS", E.tool_empire("check"))
        self.assertIn("research", E.tool_empire("pillars"))
        self.assertIn('"ok": true', E.tool_empire("run", text="research",
                                                  payload="Some useful content"))
        self.assertIn("return_pct", E.tool_empire("backtest", name="momentum"))
        self.assertIn("cash", E.tool_empire("portfolio"))
        self.assertIn("net", E.tool_empire("ledger", text="summary"))
        self.assertIn("stages", E.tool_empire("plan", text="scale with proof"))
        self.assertTrue(E.tool_empire("bogus").startswith("❌"))

    def test_never_raises(self):
        for op in ("check", "stats", "pillars", "run", "price", "backtest",
                   "portfolio", "reset_portfolio", "ledger", "plan", "playbooks"):
            with self.subTest(op=op):
                out = E.tool_empire(op, text="x")
                self.assertIsInstance(out, str)
                self.assertTrue(out)

    def test_command_dispatch(self):
        self.assertIsNone(E.handle_empire_command("other cmd"))
        self.assertIn("EMPIRE OPS", E.handle_empire_command("empire"))
        self.assertIn("research", E.handle_empire_command("empire pillars"))
        self.assertIn("return_pct", E.handle_empire_command(
            "empire backtest buy_hold 42"))


if __name__ == "__main__":
    unittest.main()
