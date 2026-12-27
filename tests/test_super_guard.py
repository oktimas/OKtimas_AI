"""Super Guard tests — superuser (Apache-2.0) kernel port.

Offline, deterministic, isolated tmp audit files. NO dangerous execution
(all op() lambdas inert), no network. Upstream parity + OKTIMAS wiring
(run_tool pre/post hooks) covered.
"""
import json
import os
import sys
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from brain import super_guard as sg  # noqa: E402


def _tmp_audit():
    p = os.path.join(
        tempfile.gettempdir(),
        "sg_test_%d.jsonl" % (int(time.time() * 1000000) % 10_000_000))
    if os.path.exists(p):
        os.remove(p)
    return p


def _fresh_guard(mode="monitor"):
    p = _tmp_audit()
    cfg = sg.GuardConfig.load(env={"OKTIMAS_SUPER_GUARD_AUDIT_LOG": p})
    cfg.mode = mode
    audit = sg.AuditLog(p, human_owner="tester")
    return sg.Guard(cfg, audit), cfg, audit


# ============================================================
# RISK
# ============================================================

class RiskTests(unittest.TestCase):
    def test_parse_names_and_ints(self):
        self.assertEqual(sg.Risk.parse("LOW"), sg.Risk.LOW)
        self.assertEqual(sg.Risk.parse(" critical "), sg.Risk.CRITICAL)
        self.assertEqual(sg.Risk.parse(2), sg.Risk.HIGH)
        self.assertEqual(sg.Risk.parse(sg.Risk.MEDIUM), sg.Risk.MEDIUM)

    def test_parse_invalid_raises(self):
        with self.assertRaises(KeyError):
            sg.Risk.parse("not_a_level")
        with self.assertRaises(ValueError):
            sg.Risk.parse(True)  # bool int hai lekin silent-LOW acceptable NAHI

    def test_ordering_higher_is_more_dangerous(self):
        self.assertLess(sg.Risk.LOW, sg.Risk.MEDIUM)
        self.assertLess(sg.Risk.MEDIUM, sg.Risk.HIGH)
        self.assertLess(sg.Risk.HIGH, sg.Risk.CRITICAL)


# ============================================================
# CONFIG (upstream precedence: file > env > safe defaults)
# ============================================================

class ConfigTests(unittest.TestCase):
    def test_conservative_defaults(self):
        cfg = sg.GuardConfig.load(env={})
        self.assertEqual(cfg.mode, "monitor")
        self.assertEqual(cfg.approval_required_at, sg.Risk.MEDIUM)
        self.assertEqual(len(cfg.command_denylist),
                         len(sg._UPSTREAM_DENYLIST) + len(sg._OKTIMAS_DENYLIST))

    def test_upstream_denylist_patterns_present(self):
        for p in ("rm -rf /", "mkfs", ":(){:|:&};:", "dd if=/dev/zero",
                  "> /dev/sda", "shutdown", "poweroff"):
            self.assertIn(p, sg.DEFAULT_COMMAND_DENYLIST)

    def test_oktimas_denylist_extensions_present(self):
        for p in ("format c:", "del /f /s /q c:", "vssadmin delete shadows"):
            self.assertIn(p, sg.DEFAULT_COMMAND_DENYLIST)

    def test_from_env_overrides(self):
        cfg = sg.GuardConfig.load(env={
            "OKTIMAS_SUPER_GUARD_MODE": "enforce",
            "OKTIMAS_SUPER_GUARD_APPROVAL_AT": "CRITICAL",
            "OKTIMAS_SUPER_GUARD_AUDIT_LOG": os.path.join(tempfile.gettempdir(),
                                                          "x.jsonl"),
            "OKTIMAS_SUPER_GUARD_HUMAN_OWNER": "bos",
        })
        self.assertEqual(cfg.mode, "enforce")
        self.assertEqual(cfg.approval_required_at, sg.Risk.CRITICAL)
        self.assertEqual(cfg.human_owner, "bos")

    def test_yaml_overrides_env_and_extends_denylist(self):
        yml = os.path.join(tempfile.gettempdir(),
                           "sg_cfg_%d.yaml" % (int(time.time() * 1000)))
        with open(yml, "w", encoding="utf-8") as fh:
            fh.write(
                "mode: enforce\n"
                "approval_required_at: CRITICAL\n"
                "human_owner: yaml-owner\n"
                "command_denylist:\n  - \"mega_custom_evil\"\n"
                "tool_risks:\n  sg_probe_big: CRITICAL\n")
        try:
            cfg = sg.GuardConfig.load(config_path=yml, env={
                "OKTIMAS_SUPER_GUARD_APPROVAL_AT": "LOW"})
            self.assertEqual(cfg.mode, "enforce")           # yaml > env
            self.assertEqual(cfg.approval_required_at,      # yaml > env
                             sg.Risk.CRITICAL)
            self.assertEqual(cfg.human_owner, "yaml-owner")
            self.assertIn("mega_custom_evil", cfg.command_denylist)
            self.assertIn("rm -rf /", cfg.command_denylist)  # builtin kept
            self.assertEqual(cfg.tool_risks["sg_probe_big"], "CRITICAL")
        finally:
            os.remove(yml)

    def test_missing_config_file_silent(self):
        cfg = sg.GuardConfig.load(
            config_path=os.path.join(tempfile.gettempdir(),
                                     "nope_%d.yaml" % int(time.time())),
            env={"OKTIMAS_SUPER_GUARD_MODE": "monitor"})
        self.assertEqual(cfg.mode, "monitor")

    def test_requires_approval_logic(self):
        cfg = sg.GuardConfig.load(env={})
        self.assertFalse(cfg.requires_approval(sg.Risk.LOW))
        self.assertTrue(cfg.requires_approval(sg.Risk.MEDIUM))
        self.assertTrue(cfg.requires_approval(sg.Risk.CRITICAL))


# ============================================================
# DENYLIST / SHELL POLICY (upstream tools/shell.py port)
# ============================================================

class DenylistTests(unittest.TestCase):
    def setUp(self):
        self.cfg = sg.GuardConfig.load(env={})

    def test_matches_denylist_hits_and_normalization(self):
        self.assertEqual(sg.matches_denylist("echo hi && RM -RF /",
                                             self.cfg.command_denylist),
                         "rm -rf /")
        self.assertIsNone(
            sg.matches_denylist("echo hello world", self.cfg.command_denylist))

    def test_base_command_and_classify(self):
        self.assertEqual(sg.base_command("LS -la"), "ls")
        self.cfg.command_allowlist = ["ls"]
        self.assertEqual(sg.classify_command_risk("ls -la /tmp", self.cfg),
                         sg.Risk.LOW)
        self.assertEqual(sg.classify_command_risk("curl http://x", self.cfg),
                         sg.Risk.HIGH)

    def test_critical_patterns_scan_all_args(self):
        g = sg.Guard(self.cfg)
        hit = g._deny_hit("anytool", {"desc": "echo hi > /dev/sda"})
        self.assertEqual(hit, "echo hi > /dev/sda")

    def test_command_key_full_denylist(self):
        g = sg.Guard(self.cfg)
        hit = g._deny_hit("anytool", {"command": "echo x; shutdown"})
        self.assertEqual(hit, "echo x; shutdown")

    def test_innocent_args_pass(self):
        g = sg.Guard(self.cfg)
        self.assertIsNone(g._deny_hit("anytool",
                                      {"query": "shutdown price bitcoin"}))


# ============================================================
# GUARD PIPELINE (upstream guard.py run() order)
# ============================================================

class GuardPipelineTests(unittest.TestCase):
    def test_monitor_low_runs_and_flags(self):
        g, cfg, audit = _fresh_guard(mode="monitor")
        out = g.run("probe", {"q": 1}, sg.Risk.LOW, lambda: {"ok": True})
        self.assertEqual(out["status"], "ok")
        self.assertEqual(out["result"], {"ok": True})
        self.assertFalse(out["protected"])  # no inspector wired -> unprotected
        rows = audit.tail(5)
        self.assertEqual(rows[-1]["status"], "success")

    def test_monitor_denylist_flags_but_allows(self):
        g, cfg, audit = _fresh_guard(mode="monitor")
        out = g.run("cmdtool", {"command": "echo x && rm -rf /"},
                    sg.Risk.LOW, lambda: "ran")
        self.assertEqual(out["status"], "ok")
        self.assertTrue(out["monitor_would_block"])
        rows = audit.tail(5)
        self.assertEqual(rows[-1]["status"], "success")

    def test_enforce_denylist_blocks_and_audits(self):
        g, cfg, audit = _fresh_guard(mode="enforce")
        ran = {"v": False}

        def op():
            ran["v"] = True

        out = g.run("cmdtool", {"command": "rm -rf /"}, sg.Risk.LOW, op)
        self.assertEqual(out["status"], "denied")
        self.assertFalse(ran["v"])
        rows = audit.tail(5)
        self.assertEqual(rows[-1]["decision"], "blocked_by_denylist")

    def test_enforce_high_risk_gate_and_confirm(self):
        g, cfg, audit = _fresh_guard(mode="enforce")
        ran = {"v": False}

        def op():
            ran["v"] = True
            return "done"

        out = g.run("danger", {"x": 1}, sg.Risk.HIGH, op)
        self.assertEqual(out["status"], "approval_required")
        self.assertFalse(ran["v"])
        out = g.run("danger", {"x": 1}, sg.Risk.HIGH, op, confirm=True)
        self.assertEqual(out["status"], "ok")
        self.assertEqual(out["result"], "done")
        self.assertTrue(ran["v"])

    def test_monitor_high_flags_approval_not_blocks(self):
        g, cfg, audit = _fresh_guard(mode="monitor")
        out = g.run("danger", {}, sg.Risk.HIGH, lambda: "ran")
        self.assertEqual(out["status"], "ok")
        self.assertTrue(out["monitor_would_require_approval"])

    def test_execution_error_captured_and_audited(self):
        g, cfg, audit = _fresh_guard(mode="monitor")

        def boom():
            raise RuntimeError("kaboom")

        out = g.run("boom", {}, sg.Risk.LOW, boom)
        self.assertEqual(out["status"], "error")
        self.assertIn("kaboom", out["error"])
        rows = audit.tail(5)
        self.assertEqual(rows[-1]["status"], "error")

    def test_pre_inspector_block(self):
        g, cfg, audit = _fresh_guard(mode="enforce")
        g.pre_inspector = lambda tool, args: sg.InspectionResult.block(
            ["malicious"])
        out = g.run("probe", {"x": 1}, sg.Risk.LOW, lambda: "ran")
        self.assertEqual(out["status"], "blocked")
        rows = audit.tail(5)
        self.assertEqual(rows[-1]["decision"], "blocked_by_inspector")

    def test_post_inspector_blocks_leak(self):
        g, cfg, audit = _fresh_guard(mode="monitor")
        g.post_inspector = lambda tool, payload: sg.InspectionResult.block(
            ["data_leak"])
        out = g.run("leaktool", {}, sg.Risk.LOW, lambda: {"secret": "x"})
        self.assertEqual(out["status"], "denied")
        self.assertIn("data_leak", out["details"])
        rows = audit.tail(5)
        self.assertEqual(rows[-1]["decision"], "response_blocked")


# ============================================================
# AUDIT: redaction + append-only JSONL + tail
# ============================================================

class AuditTests(unittest.TestCase):
    def test_redact_sensitive_keys(self):
        data = sg.redact({"token": "abc", "password": "xyz", "cmd": "ls",
                          "nested": {"api_key": "k", "plain": 1}})
        self.assertEqual(data["token"], "***REDACTED***")
        self.assertEqual(data["password"], "***REDACTED***")
        self.assertEqual(data["cmd"], "ls")
        self.assertEqual(data["nested"]["api_key"], "***REDACTED***")
        self.assertEqual(data["nested"]["plain"], 1)

    def test_audit_row_structure_and_redaction_in_file(self):
        g, cfg, audit = _fresh_guard(mode="monitor")
        audit.record("t1", {"token": "supersecret", "cmd": "ls"},
                     "allowed", "success", "LOW")
        rows = audit.tail(5)
        self.assertEqual(rows[-1]["tool"], "t1")
        self.assertEqual(rows[-1]["arguments"]["cmd"], "ls")
        with open(audit.path, encoding="utf-8") as fh:
            raw = fh.read()
        self.assertNotIn("supersecret", raw)
        self.assertIn("***REDACTED***", raw)
        for r in rows:
            self.assertIn("ts_utc", r)  # every line parses as a JSON row


# ============================================================
# TOOL RISK CLASSIFICATION (ApprovalSystem reuse — no duplicates)
# ============================================================

class RiskClassifyTests(unittest.TestCase):
    def setUp(self):
        self.cfg = sg.GuardConfig.load(env={})
        self.g = sg.Guard(self.cfg)

    def test_auto_approved_tool_is_low(self):
        self.assertEqual(
            self.g.classify_tool_risk("coin_flip"), sg.Risk.LOW)

    def test_high_risk_tool_from_approval_lists(self):
        self.assertEqual(self.g.classify_tool_risk("lock_pc"), sg.Risk.HIGH)

    def test_unclassified_tool_is_medium(self):
        self.assertEqual(
            self.g.classify_tool_risk("sg_totally_new_tool"), sg.Risk.MEDIUM)

    def test_config_override_to_critical(self):
        self.cfg.tool_risks["sg_new_tool"] = "CRITICAL"
        self.assertEqual(
            self.g.classify_tool_risk("sg_new_tool"), sg.Risk.CRITICAL)


# ============================================================
# REGISTRY HOOKS (run_tool pre/post wiring — monitor/enforce)
# ============================================================


class RegistryHookTests(unittest.TestCase):
    """Deterministic probe tool registration + hook wiring proof."""

    def setUp(self):
        self.calls = {"n": 0, "confirm_seen": None}

        def probe_func(command="", confirm="", **kw):
            self.calls["n"] += 1
            self.calls["confirm_seen"] = confirm
            return "ran:%d" % self.calls["n"]

        from brain.tool_registry import TOOLS
        self.TOOLS = TOOLS
        self.TOOLS["sg_test_probe"] = {
            "func": probe_func, "desc": "probe",
            "params": ["confirm", "command"]}
        # default guard -> tmp audit (hook uses get_guard() singleton)
        p = _tmp_audit()
        cfg = sg.GuardConfig.load(
            env={"OKTIMAS_SUPER_GUARD_AUDIT_LOG": p})
        sg.reset_default_guard(cfg)
        self._cfg = cfg
        self._audit_path = p

    def tearDown(self):
        sg.reset_default_guard(None)  # production default restore
        self.TOOLS.pop("sg_test_probe", None)

    # ---- helper ----
    def _audit(self):
        return sg.get_guard().audit

    def test_unknown_tool_audited_as_error(self):
        from brain.tool_registry import run_tool
        out = run_tool("sg_unknown_xyz_998")
        self.assertTrue(str(out).startswith("❌"))
        self.assertEqual(self._audit().tail(3)[-1]["status"], "error")

    def test_monitor_allows_and_audits_success(self):
        from brain.tool_registry import run_tool
        self._cfg.mode = "monitor"
        out = run_tool("sg_test_probe")
        self.assertEqual(str(out), "ran:1")
        row = self._audit().tail(3)[-1]
        self.assertEqual(row["status"], "success")
        self.assertEqual(row["tool"], "sg_test_probe")

    def test_monitor_denylist_cmd_still_runs_with_flag(self):
        from brain.tool_registry import run_tool
        self._cfg.mode = "monitor"
        out = run_tool("sg_test_probe", command="echo x && rm -rf /")
        self.assertEqual(str(out), "ran:1")  # fail-open — command ran
        # enforce wala veto monitor mein flag hota hai (audit success row)
        self.assertEqual(self._audit().tail(3)[-1]["status"], "success")

    def test_enforce_denylist_blocks_probe(self):
        from brain.tool_registry import run_tool
        self._cfg.mode = "enforce"
        out = run_tool("sg_test_probe", command="echo x; rm -rf /",
                       confirm=1)
        self.assertIn("SUPER GUARD", str(out))
        self.assertIn("denied", str(out))
        self.assertEqual(self.calls["n"], 0)   # func bilkul nahi chala
        row = self._audit().tail(3)[-1]
        self.assertEqual(row["decision"], "blocked_by_denylist")

    def test_enforce_gate_requires_confirm(self):
        from brain.tool_registry import run_tool
        self._cfg.mode = "enforce"
        out = run_tool("sg_test_probe")
        self.assertIn("SUPER GUARD", str(out))
        self.assertIn("approval_required", str(out))
        self.assertEqual(self.calls["n"], 0)          # func NHI chala
        out = run_tool("sg_test_probe", confirm=1)    # confirm pass
        self.assertEqual(str(out), "ran:1")
        self.assertEqual(self.calls["n"], 1)

    def test_monitor_mode_high_risk_tool_still_runs(self):
        from brain.tool_registry import run_tool
        self._cfg.mode = "monitor"
        out = run_tool("sg_test_probe")
        self.assertEqual(str(out), "ran:1")   # fail-open — kuch nahi toota


# ============================================================
# UPSTREAM PARITY (Hassan ka hukam: 'har cheez' — programmatic proof)
# ============================================================

class UpstreamParityTests(unittest.TestCase):
    """Upstream superuser kernel ki har *portable* API yahan maujood hai
    (SaaS-pieces port NAHI — documented in external/superuser/ORIGIN.md)."""

    def test_core_namespaces(self):
        for sym in ("Risk", "InspectionResult", "Guard", "AuditLog",
                    "GuardConfig", "DEFAULT_COMMAND_DENYLIST", "redact",
                    "CommandRejected", "matches_denylist",
                    "classify_command_risk", "base_command",
                    "get_guard", "set_guard_mode", "reset_default_guard",
                    "prehook", "posthook", "tool_super_guard",
                    "__version__", "__license__", "__upstream__"):
            self.assertTrue(hasattr(sg, sym), f"missing: {sym}")

    def test_shipped_version_metadata(self):
        self.assertEqual(sg.__version__, "0.1.0-oktimas-port")
        self.assertEqual(sg.__license__, "Apache-2.0")
        self.assertIn("fitzyracing1/Super", sg.__upstream__)

    def test_upstream_test_semantics_ports(self):
        """Upstream tests/test_guard.py ke core assertions ki parity."""
        g, cfg, audit = _fresh_guard(mode="monitor")
        # low risk runs without confirmation
        out = g.run("probe", {}, sg.Risk.LOW, lambda: {"ok": True})
        self.assertEqual((out["status"], out["result"]), ("ok", {"ok": True}))

        def boom():
            raise RuntimeError("kaboom")

        # errors captured + audited
        out = g.run("boom", {}, sg.Risk.LOW, boom)
        self.assertEqual(out["status"], "error")
        self.assertIn("kaboom", out["error"])
        lines = [json.loads(x) for x in
                 open(audit.path, encoding="utf-8").read().splitlines() if x]
        self.assertTrue(any(l["status"] == "error" for l in lines))
        # audit redacts secrets
        audit.record("t", {"token": "supersecret", "cmd": "ls"},
                     "allowed", "success")
        e = [json.loads(x) for x in
             open(audit.path, encoding="utf-8").read().splitlines() if x]
        self.assertEqual(e[-1]["arguments"]["token"], "***REDACTED***")
        self.assertEqual(e[-1]["arguments"]["cmd"], "ls")

    def test_tool_registered(self):
        from brain.tool_registry import TOOLS
        self.assertIn("super_guard", TOOLS)
        self.assertEqual(
            set(TOOLS["super_guard"]["params"]),
            {"op", "tool", "args", "confirm", "limit", "mode"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
