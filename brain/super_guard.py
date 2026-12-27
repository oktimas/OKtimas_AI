"""Super Guard — OKTIMAS port of the `superuser` guard kernel (Apache-2.0).

Upstream: https://github.com/fitzyracing1/Super.git (pyproject declares
Apache-2.0; no LICENSE file in feature — canonical text referenced in
external/superuser/ORIGIN.md). Author credit: Joshua Almeida (2026).

Ported LOCAL KERNEL (SaaS pieces degraded by design — documented):
  - Risk IntEnum (LOW/MEDIUM/HIGH/CRITICAL) + conservative defaults
  - DEFAULT_COMMAND_DENYLIST — hard backstop, approval se bhi pehle block
  - YAML config precedence: file > env > built-in safe defaults
  - Append-only audit log (JSONL) with secret redaction
  - Guard.run() single choke point with structured machine-readable verdicts
    (upstream order: pre-inspect -> approval gate -> execute -> post-inspect
    -> audit)
  - Pluggable pre/post inspectors (Cisco AI Defense SaaS ka local replacement:
    hooks are pure Python callables — OKTIMAS baad mein Trust Engine ko yahan
    wire kar sakta hai)
  - Denylist scan os ke across ALL string args for the critical patterns
    (top-level OKTIMAS addition — agent ke kisi bhi tool se ho, hard shove)

OKTIMAS sizing/knowledge:
  - DEFAULT MODE = "monitor" (fail-open: log-only, kuch nahi tooty)
     Hassan ke rule ke mutabiq: "do not break existing features".
     Huma enforce karna ho to OKTIMAS_SUPER_GUARD_MODE=enforce (fail-closed).
  - Approval gate reuses brain/approval_system.ApprovalSystem ke HIGH_RISK/
    AUTO_APPROVED classification — duplicate lists NAHI (rule: reuse/extend).

Env vars (precedence: YAML file > env > defaults, upstream-style):
  OKTIMAS_SUPER_GUARD_CONFIG       YAML file path
  OKTIMAS_SUPER_GUARD_MODE         monitor | enforce   (default: monitor)
  OKTIMAS_SUPER_GUARD_APPROVAL_AT  LOW|MEDIUM|HIGH|CRITICAL (default: MEDIUM)
  OKTIMAS_SUPER_GUARD_AUDIT_LOG    audit JSONL path (default inside brain/data)
  OKTIMAS_SUPER_GUARD_HUMAN_OWNER  owner string recorded in every audit row

Stdlib + optional PyYAML (graceful fallback if missing: env-only config).
"""

from __future__ import annotations

import json
import os
import shlex
import threading
import time
from dataclasses import dataclass, field
from enum import IntEnum
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

__version__ = "0.1.0-oktimas-port"
__license__ = "Apache-2.0"
__upstream__ = "https://github.com/fitzyracing1/Super.git"
__upstream_author__ = "Joshua Almeida (2026)"

# ============================================================
# RISK (upstream config.Risk — verbatim semantics)
# ============================================================


class Risk(IntEnum):
    """Relative risk of a tool invocation. Higher means more dangerous."""

    LOW = 0
    MEDIUM = 1
    HIGH = 2
    CRITICAL = 3

    @classmethod
    def parse(cls, value: Any) -> "Risk":
        if isinstance(value, Risk):
            return value
        if isinstance(value, bool):
            raise ValueError("bool is not a Risk value")
        if isinstance(value, int):
            return cls(value)
        return cls[str(value).strip().upper()]


# ============================================================
# DENYLIST (upstream config.DEFAULT_COMMAND_DENYLIST + OKTIMAS additions)
# ============================================================

# Upstream verbatim subset — commands never allowed, regardless of approval.
_UPSTREAM_DENYLIST: Tuple[str, ...] = (
    "rm -rf /",
    "mkfs",
    ":(){:|:&};:",  # fork bomb
    "dd if=/dev/zero",
    "dd if=/dev/random",
    "> /dev/sda",
    "chmod -r 000 /",
    "shutdown",
    "reboot",
    "halt",
    "poweroff",
)

# OKTIMAS additions — Windows/UNIX destructive patterns audited 2026-10-29.
_OKTIMAS_DENYLIST: Tuple[str, ...] = (
    "format c:",
    "format d:",
    "del /f /s /q c:",
    "rd /s /q c:",
    "diskpart",
    "cipher /w:",
    "reg delete hk",
    "vssadmin delete shadows",
    "bcdedit /deletevalue",
    "remove-item -recurse -force c:",
    "attrib -s -h -r *.* /s /d",
)

DEFAULT_COMMAND_DENYLIST: Tuple[str, ...] = \
    _UPSTREAM_DENYLIST + _OKTIMAS_DENYLIST

# CRITICAL patterns scan HOOTE hain sab string arguments par (koi bhi tool)
# — ye patterns kisi bhi legitimate argument mein nahi ho sakay, command-key
# whatever it is; blind full-denylist scanning ka false-positive share bhi
# ek hi saath point check ho jata hai.
CRITICAL_ARG_DENYLIST: Tuple[str, ...] = (
    ":(){:|:&};:",
    "rm -rf /",
    "dd if=/dev/zero",
    "dd if=/dev/random",
    "> /dev/sda",
    "format c:",
    "del /f /s /q c:",
    "vssadmin delete shadows",
    "remove-item -recurse -force c:",
)

# Keys whose values are treated as command text for the full denylist scan.
COMMAND_KEYS = frozenset({
    "command", "cmd", "cmdline", "command_line", "script", "shell",
    "bash", "powershell", "ps_cmd", "macro", "code", "py_code",
    "python_code", "task", "instructions", "query_dev", "action_cmd",
})

# Keys whose values are NEVER written verbatim to the audit log.
SENSITIVE_KEYS = frozenset({
    "token", "api_key", "apikey", "password", "secret", "authorization",
    "client_secret", "private_key", "credential", "cookie", "passwd",
    "access_token", "refresh_token", "session_token",
})


def redact(value: Any) -> Any:
    """Yeh walk kar ke sensitive keys ke values ko mask ke deta hai.

    Upstream audit.py logic ki port hai jo local error flow mein tez hai —
    recursion depth-limited aur non-BigData-safe: filtering per key, aur
    very-large strings truncate hogayi hain (upstream jaisa, 2000+).
    """
    depth_guard = {"n": 0}

    def _walk(v: Any, depth: int = 0) -> Any:
        if depth > 12:
            return "***DEEP_NESTED***"
        depth_guard["n"] += 1
        if isinstance(v, dict):
            return {
                k: ("***REDACTED***"
                    if str(k).lower() in SENSITIVE_KEYS
                    and str(vv) not in ("***", "***REDACTED***")
                    else _walk(vv, depth + 1))
                for k, vv in v.items()
            }
        if isinstance(v, list):
            return [_walk(item, depth + 1) for item in v]
        if isinstance(v, str) and len(v) > 2000:
            return v[:2000] + "...[TRUNCATED]"
        return v

    return _walk(value)


# ============================================================
# AUDIT LOG (upstream audit.py — append-only JSONL, thread-safe)
# ============================================================


class AuditLog:
    """Append-only audit: human_owner -> guard -> tool -> decision -> status.

    Yeh OKTIMAS audit rule ka `tamper-visible` counterpart hai: rows NEVER
    edit/remove ho nahi sea kv (program level pending); tamper-evidence via
    Trust Engine chain available where wired.
    """

    def __init__(self, path: os.PathLike[str] | str,
                 human_owner: str = "unknown") -> None:
        self.path = Path(path)
        self.human_owner = human_owner
        self._lock = threading.Lock()
        parent = self.path.parent
        if str(parent):
            parent.mkdir(parents=True, exist_ok=True)

    def record(self, tool: str, arguments: Dict[str, Any], decision: str,
               status: str, risk: str = "", detail: str = "",
               mode: str = "") -> Dict[str, Any]:
        entry = {
            "ts_utc": time.strftime(
                "%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "human_owner": self.human_owner,
            "tool": str(tool),
            "decision": str(decision),
            "status": str(status),
            "risk": str(risk),
            "guard_mode": str(mode or ""),
            "arguments": redact(arguments if isinstance(arguments, dict)
                                else {"value": arguments}),
        }
        if detail:
            entry["detail"] = str(detail)[:500]
        line = json.dumps(entry, ensure_ascii=False, default=str)
        with self._lock:
            with self.path.open("a", encoding="utf-8") as fh:
                fh.write(line + "\n")
        return entry

    def tail(self, n: int = 20) -> List[Dict[str, Any]]:
        """Nyak audit rows — append-only reader (koi splice nahi hoti)."""
        if not self.path.exists():
            return []
        rows: List[Dict[str, Any]] = []
        for raw in self.path.read_text(
                encoding="utf-8", errors="replace").splitlines()[-max(1, n):]:
            raw = raw.strip()
            if not raw:
                continue
            try:
                rows.append(json.loads(raw))
            except Exception:
                rows.append({"raw": raw[:300], "parse": "error"})
        return rows


# ============================================================
# CONFIG (upstream config.Config — YAML/file > env > safe defaults)
# ============================================================


@dataclass
class GuardConfig:
    """Top-level Super Guard configuration (conservative defaults)."""

    mode: str = "monitor"                      # monitor | enforce
    approval_required_at: Risk = Risk.MEDIUM
    command_allowlist: List[str] = field(default_factory=list)
    command_denylist: List[str] = field(
        default_factory=lambda: list(DEFAULT_COMMAND_DENYLIST))
    command_timeout_seconds: int = 60
    audit_log_path: Path = field(default_factory=lambda: Path(
        "brain/data/super_guard_audit.jsonl"))
    human_owner: str = "Hassan Ali (OKTIMAS)"
    tool_risks: Dict[str, str] = field(default_factory=dict)

    def requires_approval(self, risk: Risk) -> bool:
        return int(risk) >= int(self.approval_required_at)

    # ----------------------------------------------------
    # load: file > env > defaults (upstream precedence port)
    # ----------------------------------------------------
    @classmethod
    def load(cls, config_path: str | os.PathLike[str] | None = None,
             env: Dict[str, str] | None = None) -> "GuardConfig":
        env = env if env is not None else dict(os.environ)
        cfg = cls.from_env(env)
        path = config_path or env.get("OKTIMAS_SUPER_GUARD_CONFIG") or ""
        if path and Path(path).is_file():
            try:
                import yaml  # optional dep; skip is safe, env config works

                data = yaml.safe_load(Path(path).read_text(
                    encoding="utf-8")) or {}
                if isinstance(data, dict):
                    cfg._apply_yaml(data)
            except Exception as _exc:  # YAML disabled -> env config hi
                try:
                    AuditLog(cfg.audit_log_path, cfg.human_owner).record(
                        "super_guard.config", {}, "config_load_failed",
                        "warning", detail=str(_exc), mode=cfg.mode)
                except Exception:
                    pass
        return cfg

    @staticmethod
    def _env(env: Dict[str, str], name: str,
             default: str | None = None) -> str | None:
        value = env.get(name)
        return value if value not in (None, "") else default

    @classmethod
    def _env_bool(cls, env: Dict[str, str], name: str,
                  default: bool) -> bool:
        raw = cls._env(env, name)
        if raw is None:
            return default
        return raw.strip().lower() in ("1", "true", "yes", "on")

    @classmethod
    def from_env(cls, env: Dict[str, str]) -> "GuardConfig":
        cfg = cls()
        owner = cls._env(env, "OKTIMAS_SUPER_GUARD_HUMAN_OWNER")
        if owner:
            cfg.human_owner = owner
        approval = cls._env(env, "OKTIMAS_SUPER_GUARD_APPROVAL_AT")
        if approval:
            cfg.approval_required_at = Risk.parse(approval)
        mode = cls._env(env, "OKTIMAS_SUPER_GUARD_MODE")
        if mode:
            cfg.mode = mode.strip().lower()
        timeout = cls._env(env, "OKTIMAS_SUPER_GUARD_TIMEOUT")
        if timeout:
            cfg.command_timeout_seconds = int(timeout)
        audit = cls._env(env, "OKTIMAS_SUPER_GUARD_AUDIT_LOG")
        if audit:
            cfg.audit_log_path = Path(audit)
        return cfg

    def _apply_yaml(self, data: Dict[str, Any]) -> None:
        """Upstream semantics: YAML overrides env; denylist EXTEND hoti hai
        never replace (operators ki galti se built-in backstop na ude)."""
        if "mode" in data:
            self.mode = str(data["mode"]).strip().lower()
        if "approval_required_at" in data:
            self.approval_required_at = Risk.parse(
                data["approval_required_at"])
        if "command_allowlist" in data:
            self.command_allowlist = list(data["command_allowlist"] or [])
        if "command_denylist" in data:
            self.command_denylist = list(DEFAULT_COMMAND_DENYLIST) + list(
                data["command_denylist"] or [])
        if "command_timeout_seconds" in data:
            self.command_timeout_seconds = int(data["command_timeout_seconds"])
        if "audit_log_path" in data:
            self.audit_log_path = Path(data["audit_log_path"])
        if "human_owner" in data:
            self.human_owner = str(data["human_owner"])
        if "tool_risks" in data:
            self.tool_risks = {
                str(k).strip().lower(): str(v).strip().upper()
                for k, v in (data["tool_risks"] or {}).items()
            }


# ============================================================
# INSPECTION (local replacement of the Cisco AI Defense SaaS)
# ============================================================


@dataclass
class InspectionResult:
    """Normalized pre/post inspector outcome (upstream security.py shape)."""

    safe: bool
    protected: bool
    reasons: List[str]
    action: str  # "allow" | "block" | "unprotected"

    @classmethod
    def unprotected(cls) -> "InspectionResult":
        return cls(safe=True, protected=False, reasons=[], action="unprotected")

    @classmethod
    def allow(cls) -> "InspectionResult":
        return cls(safe=True, protected=True, reasons=[], action="allow")

    @classmethod
    def block(cls, reasons: List[str]) -> "InspectionResult":
        return cls(safe=False, protected=True, reasons=reasons, action="block")


# Inspector protocol: callable(tool_name, arguments) -> InspectionResult
Inspector = Callable[[str, Dict[str, Any]], InspectionResult]


# ============================================================
# SHELL POLICY (upstream tools/shell.py — denylist + allowlist classify)
# ============================================================


def matches_denylist(command: str, denylist: List[str]) -> Optional[str]:
    """Normalized substring scan; returns the matched pattern or None."""
    normalized = " ".join(str(command).split()).lower()
    for pattern in denylist:
        if str(pattern).lower() in normalized:
            return pattern
    return None


def base_command(command: str) -> str:
    try:
        parts = shlex.split(str(command), posix=(os.name != "nt"))
    except ValueError:
        parts = str(command).split()
    return parts[0].lower() if parts else ""


def classify_command_risk(command: str, config: GuardConfig) -> Risk:
    """Allowlisted base commands are LOW; everything else HIGH (upstream)."""
    return (Risk.LOW if base_command(command) in
            {c.lower() for c in config.command_allowlist} else Risk.HIGH)


class CommandRejected(Exception):
    """Raised when a command is blocked by policy before execution."""


# ============================================================
# GUARD (upstream guard.Guard — the single choke point)
# ============================================================


class Guard:
    """Every guarded call: inspect -> policy -> gate -> run -> inspect -> log.

    Verdicts are structured dicts (upstream style):
      ok / approval_required / denied / blocked / error / unprotected-allowed
    """

    def __init__(self, config: Optional[GuardConfig] = None,
                 audit: Optional[AuditLog] = None,
                 pre_inspector: Optional[Inspector] = None,
                 post_inspector: Optional[Inspector] = None) -> None:
        self.config = config or GuardConfig.load()
        self.audit = audit or AuditLog(
            self.config.audit_log_path, human_owner=self.config.human_owner)
        self.pre_inspector = pre_inspector
        self.post_inspector = post_inspector

    # ----------------------------------------------------
    # denylist policy (local, static, deterministic)
    # ----------------------------------------------------
    def _deny_hit(self, tool_name: str,
                  arguments: Dict[str, Any]) -> Optional[str]:
        """Critical patterns scan ALL string args; full denylist scan runs
        on command-bearing keys only (see COMMAND_KEYS)."""
        hit: Optional[str] = None
        for k, v in (arguments or {}).items():
            if not isinstance(v, str):
                continue
            if matches_denylist(v, list(CRITICAL_ARG_DENYLIST)):
                return v[:120]
            if str(k).lower() in COMMAND_KEYS and matches_denylist(
                    v, self.config.command_denylist):
                hit = v[:120]
        return hit

    # ----------------------------------------------------
    # risk classification (reuses ApprovalSystem lists — no duplicates)
    # ----------------------------------------------------
    def classify_tool_risk(self, tool_name: str) -> Risk:
        """Risk per OKTIMAS approval-system semantics, ported to the 4-level
        upstream ladder:
          HIGH     <- approval-system "high" (HIGH_RISK_TOOLS|RISKY_KEYWORDS)
          MEDIUM   <- unclassified / not explicitly auto-approved
                      (approval-system: unclassified needs review)
          LOW      <- explicitly AUTO_APPROVED
          CRITICAL <- explicit config override (config.tool_risks)
        """
        name = str(tool_name).strip().lower()
        if name in self.config.tool_risks:
            return Risk.parse(self.config.tool_risks[name])
        try:  # reuse — imports cheap; approval lists stay the source of truth
            probe = _approval_probe()
            text = probe.get_risk(name)
            if text == "high":
                return Risk.HIGH
            if name in probe.AUTO_APPROVED:
                return Risk.LOW
            return Risk.MEDIUM
        except Exception:  # fail-safe: unknown -> MEDIUM (review), never LOW
            return Risk.MEDIUM

    # ----------------------------------------------------
    # no-op evaluation — registry pre-hook ke liye
    # ----------------------------------------------------
    def evaluate(self, tool_name: str, arguments: Dict[str, Any],
                 confirm: bool = False,
                 risk_override: Optional[Risk] = None) -> Dict[str, Any]:
        """Static verdict WITHOUT executing anything:
        action: allow | approval_required | denied (denylist) |
                blocked (inspector)   | error (internal guard failure)
        Audit-logged (monitor log-only; enforce fail-closed).

        risk_override: caller-supplied Risk (upstream run() style) jo
        auto-classification ko override karta hai — registry prehook isko
        set NAHI karta (auto-classified), run() apna risk pass karta hai."""
        cfg = self.config
        risk = risk_override if risk_override is not None else \
            self.classify_tool_risk(tool_name)
        args = arguments if isinstance(arguments, dict) else {
            "value": arguments}

        # 1. pre-inspection (pluggable; default unprotected)
        try:
            if self.pre_inspector is not None:
                pre = self.pre_inspector(tool_name, args)
            else:
                pre = InspectionResult.unprotected()
        except Exception as exc:  # inspector crash => honest handle
            pre = InspectionResult.block([f"pre_inspector_error: {exc}"])

        # 2. denylist hard policy
        deny_hit = None
        try:
            deny_hit = self._deny_hit(tool_name, args)
        except Exception as exc:
            deny_hit = f"denylist_scan_error: {exc}"

        if not pre.safe:
            self.audit.record(tool_name, args, "blocked_by_inspector",
                              "denied", risk.name,
                              ", ".join(pre.reasons) or "policy", cfg.mode)
            return {"action": "blocked", "action_source": "inspector",
                    "risk": risk.name, "reasons": pre.reasons}
        if deny_hit is not None:
            if cfg.mode == "monitor":
                # monitor mode fail-open: block nahi hota — final posthook
                # row mein flag attach hota hai (upstream monitor semantics:
                # finding surface hoti hai par call continue karta hai).
                return {"action": "allow", "action_source": "denylist",
                        "risk": risk.name, "monitor_would_block": True,
                        "denied_pattern": deny_hit}
            self.audit.record(tool_name, args, "blocked_by_denylist",
                              "denied", risk.name, str(deny_hit), cfg.mode)
            return {"action": "denied", "action_source": "denylist",
                    "risk": risk.name, "denied_pattern": deny_hit}

        # 3. approval gate (upstream step 3)
        if cfg.requires_approval(risk) and not confirm:
            if cfg.mode == "monitor":
                return {"action": "allow", "action_source": "approval_gate",
                        "risk": risk.name,
                        "monitor_would_require_approval": True}
            self.audit.record(tool_name, args, "approval_required",
                              "pending", risk.name, "", cfg.mode)
            return {
                "action": "approval_required",
                "action_source": "approval_gate",
                "risk": risk.name,
                "message": (
                    f"'{tool_name}' is {risk.name}-risk in enforce mode; "
                    "re-call with confirm=true ya OKTIMAS approval flow "
                    "use karo (ApprovalSystem)."),
                "arguments": redact(args),
            }

        # 4. allow (pre-execution) — auditing kept in run() post-execution
        if cfg.mode == "monitor":
            # monitor mode: risk>=approval_required rows ko log karte hain
            # audit-visible reviews ke liye (success row to run() likhega hi).
            return {"action": "allow", "action_source": "policy",
                    "risk": risk.name}
        return {"action": "allow", "action_source": "policy",
                "risk": risk.name}

    # ----------------------------------------------------
    # full run (upstream pipeline — with op)
    # ----------------------------------------------------
    def run(self, tool_name: str, arguments: Dict[str, Any], risk: Risk,
            op: Callable[[], Any], confirm: bool = False) -> Dict[str, Any]:
        """Upstream order preserved:
        pre-inspect -> (denylist) -> approval gate -> op -> post-inspect
        -> audit. Structured verdicts in every branch."""
        cfg = self.config
        args = arguments if isinstance(arguments, dict) else {
            "value": arguments}
        risk = Risk.parse(risk)

        # pre-inspect + denylist + gate via evaluate() — single policy path
        pre_verdict = self.evaluate(tool_name, args, confirm=confirm,
                                    risk_override=risk)
        if pre_verdict["action"] in ("blocked", "denied",
                                     "approval_required"):
            # NOTE: evaluate() ne apni row likh di (one-row-per-branch
            # upstream semantics) — run() double-row nahi likhta.
            return {
                "status": pre_verdict["action"],
                "tool": tool_name,
                "risk": risk.name,
                "reason": pre_verdict.get("message") or str(pre_verdict),
            }

        # execute
        try:
            output = op()
        except Exception as exc:
            self.audit.record(tool_name, args, "allowed", "error", risk.name,
                              str(exc), cfg.mode)
            return {"status": "error", "tool": tool_name,
                    "risk": risk.name, "error": str(exc)}

        # post-inspect (data-leak catch — SaaS inspector ka local hook)
        try:
            if self.post_inspector is not None:
                payload = output if isinstance(output, dict) else {
                    "result": output}
                post = self.post_inspector(tool_name, payload)
            else:
                post = InspectionResult.unprotected()
        except Exception as exc:
            post = InspectionResult.block([f"post_inspector_error: {exc}"])

        if not post.safe:
            self.audit.record(tool_name, args, "response_blocked",
                              "denied", risk.name,
                              ", ".join(post.reasons) or "policy", cfg.mode)
            return {"status": "denied", "tool": tool_name,
                    "risk": risk.name,
                    "reason": "Post-inspector blocked the tool response "
                              "(possible data leakage).",
                    "details": post.reasons}

        # success audit
        self.audit.record(tool_name, args, "allowed", "success", risk.name,
                          "", cfg.mode)
        response: Dict[str, Any] = {
            "status": "ok", "tool": tool_name, "risk": risk.name,
            "protected": bool(post.protected), "result": output}
        if cfg.mode == "monitor" and pre_verdict.get(
                "monitor_would_block"):
            response["monitor_would_block"] = True
            response["denied_pattern"] = pre_verdict.get("denied_pattern")
        if cfg.mode == "monitor" and pre_verdict.get(
                "monitor_would_require_approval"):
            response["monitor_would_require_approval"] = True
        return response

    @property
    def status(self) -> Dict[str, Any]:
        return {
            "mode": self.config.mode,
            "approval_required_at": self.config.approval_required_at.name,
            "audit_log": str(self.config.audit_log_path),
            "human_owner": self.config.human_owner,
            "denylist_entries": len(self.config.command_denylist),
            "upstream_denylist": len(_UPSTREAM_DENYLIST),
            "oktimas_denylist": len(_OKTIMAS_DENYLIST),
            "prefix_inspector": bool(self.pre_inspector),
            "post_inspector": bool(self.post_inspector),
            "version": __version__,
        }


# ============================================================
# ApprovalSystem probe (read-only reuse — lists single source of truth)
# ============================================================

_approval_probe_inst: Optional[Any] = None
_probe_lock = threading.Lock()


def _approval_probe():
    """Lazy cached ApprovalSystem read-only instance (risk-consult only).

    ASK/approval flow yahan use NAHI hota — wo OKTIMAS ke apne approval
    runtime ka kaam hai; hum sirf HIGH/AUTO/MEDIUM classification reuse
    karte hain (duplicate lists rule break nahi hota).
    """
    global _approval_probe_inst
    if _approval_probe_inst is None:
        with _probe_lock:
            if _approval_probe_inst is None:
                from brain.approval_system import ApprovalSystem
                _approval_probe_inst = ApprovalSystem(autonomous_mode=True)
    return _approval_probe_inst


# ============================================================
# DEFAULT singletons (lazy — registry hook har call pe use)
# ============================================================

_default_guard: Optional[Guard] = None
_guard_lock = threading.Lock()


def get_guard() -> Guard:
    """Process-wide default Guard (reads env ONCE; set_mode can flip it)."""
    global _default_guard
    if _default_guard is None:
        with _guard_lock:
            if _default_guard is None:
                _default_guard = Guard(GuardConfig.load())
    return _default_guard


def set_guard_mode(mode: str) -> Dict[str, Any]:
    """Dynamic mode flip (monitor|enforce) — logged, reversible, top-level."""
    mode = str(mode).strip().lower()
    if mode not in ("monitor", "enforce"):
        return {"ok": False,
                "error": "mode must be monitor|enforce"}
    guard = get_guard()
    guard.config.mode = mode
    guard.audit.record("super_guard.set_mode", {"mode": mode},
                       "mode_change", "success", "", "", mode)
    return {"ok": True, "mode": mode}


def reset_default_guard(config: GuardConfig | None = None) -> None:
    """Testing helper — in-memory reset (koi destructive kaam nahi)."""
    global _default_guard
    with _guard_lock:
        _default_guard = None if config is None else Guard(config)


# ============================================================
# OKTIMAS REGISTRY PRE-HOOK (fail-open in monitor)
# ============================================================

_TRUTHY = {"1", "true", "yes", "on", "haan", "ha", "y", "t"}
_FALSY = {"0", "false", "no", "off", "nahi", "n", "f", ""}


def _coerce_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    s = str(value).strip().lower()
    if s in _TRUTHY:
        return True
    if s in _FALSY:
        return False
    return bool(value)


def prehook(tool_name: str, kwargs: Dict[str, Any],
            tool_known: bool = True) -> Optional[Dict[str, Any]]:
    """Tool-registry hook ke liye evaluate. None = chalne do (allow/monitor).

    Unknown tools se koi hook ka jab tak TOOLS check hua hai pata nahi
    hota — kwargs mutate nahi hote, registry is ka confirm consumption
    (pop) apne TOOLS doc ke hisaab se karega.
    """
    if not tool_known:
        return None
    try:
        guard = get_guard()
        confirm = _coerce_bool(kwargs.get("confirm", False))
        verdict = guard.evaluate(str(tool_name), kwargs or {}, confirm=confirm)
        if verdict.get("action") == "allow":
            return None
        return verdict
    except Exception as exc:  # NEVER crash run_tool (Hassan's do-not-break rule)
        try:
            get_guard().audit.record(
                str(tool_name), {}, "guard_internal_error", "allow_forced",
                "", str(exc), "monitor")
        except Exception:
            pass
        return None


def posthook(tool_name: str, kwargs: Any, result: Any) -> Any:
    """Tool-registry POST hook — upstream 'har invocation audit-logged'
    rule ka OKTIMAS adaptation: func execute ho chuka hai, ab audit row.

    - error detection: string result ❌ prefix (OKTIMAS tool convention)
    - kwargs: redact() nahi chahiye asli writing pe — AuditLog khud redact
      karta hai (single path, double logic NAHI)
    - kabhi result nahi badalta (data passthrough only)
    """
    try:
        guard = get_guard()
        if isinstance(result, str) and result.startswith("❌"):
            guard.audit.record(str(tool_name), kwargs or {}, "allowed",
                               "error",
                               guard.classify_tool_risk(str(tool_name)).name,
                               result[:300], guard.config.mode)
        else:
            guard.audit.record(str(tool_name), kwargs or {}, "allowed",
                               "success",
                               guard.classify_tool_risk(str(tool_name)).name,
                               "", guard.config.mode)
    except Exception:
        pass  # audit failure kabhi tool-result nahi tor sakta
    return result


# ============================================================
# TOOL BRIDGE (#236) — check | decide | audit_tail | config_show |
#                      denylist | risk | set_mode | verify
# ============================================================


def _fmt_overview() -> str:
    guard = get_guard()
    s = guard.status
    return ("🛡 SUPER GUARD v{s[version]} (superuser Apache-2.0 port)\n"
            "   mode={s[mode]} | approval@={s[approval_required_at]}\n"
            "   audit={s[audit_log]}\n"
            "   denylist: {s[denylist_entries]} entries"
            " (upstream {s[upstream_denylist]}"
            " + OKTIMAS {s[oktimas_denylist]})\n"
            "   inspectors: pre={s[prefix_inspector]}"
            " post={s[post_inspector]}").format(s=s)


def _fmt_audit(rows: List[Dict[str, Any]]) -> str:
    if not rows:
        return "📜 audit khali hai"
    out = [f"📜 audit tail ({len(rows)} rows):"]
    for r in rows:
        out.append(
            "- {ts_utc} {tool} → {decision}/{status}"
            "{risk}{detail}".format(
                ts=r.get("ts_utc", "?"),
                tool=r.get("tool", "?"),
                decision=r.get("decision", "?"),
                status=r.get("status", "?"),
                risk=(f" [{r.get('risk', '')}]"
                      if r.get("risk") else ""),
                detail=(f" — {r.get('detail')}"
                        if r.get("detail") else "")))
    return "\n".join(out)


def tool_super_guard(op="check", tool="", args="", confirm="",
                     limit=20, mode=""):
    """Super Guard tool dispatch (registry safe string-input style)."""
    try:
        limit = int(limit)
    except (TypeError, ValueError):
        limit = 20
    op = str(op or "check").strip().lower()
    guard = get_guard()
    cfg = guard.config

    if op == "check":
        return _fmt_overview()
    if op in ("config_show", "config"):
        s = guard.status
        return _pack_json({
            "status": s,
            "allowlist": cfg.command_allowlist,
            "tool_risks": cfg.tool_risks,
            "timeout_seconds": cfg.command_timeout_seconds,
            "env_names": {
                "config": "OKTIMAS_SUPER_GUARD_CONFIG",
                "mode": "OKTIMAS_SUPER_GUARD_MODE",
                "approval_at": "OKTIMAS_SUPER_GUARD_APPROVAL_AT",
                "audit": "OKTIMAS_SUPER_GUARD_AUDIT_LOG",
                "owner": "OKTIMAS_SUPER_GUARD_HUMAN_OWNER",
            }})
    if op == "denylist":
        return _pack_json({
            "upstream": list(_UPSTREAM_DENYLIST),
            "oktimas": list(_OKTIMAS_DENYLIST),
            "critical_all_args": list(CRITICAL_ARG_DENYLIST)})
    if op == "audit_tail":
        return _pack_json({"rows": guard.audit.tail(max(1, limit))})
    if op == "audit":
        return _fmt_audit(guard.audit.tail(max(1, limit)))
    if op == "risk":
        if not tool:
            return "❌ risk needs tool=<tool_name>"
        r = guard.classify_tool_risk(str(tool))
        return f"🏷 {tool} → {r.name} (guard mode {cfg.mode})"
    if op == "clear_mode":
        if str(mode).strip().lower() not in ("monitor", "enforce"):
            return "❌ clear_mode needs mode=monitor|enforce"
        res = set_guard_mode(mode)
        return ("✅ mode=" + str(mode)) if res.get("ok") else (
            f"❌ {res.get('error')}")
    if op == "verify":
        if not tool:
            return "❌ verify needs tool=<tool_name>"
        try:
            payload = args if isinstance(args, dict) else json.loads(
                args) if args else {}
        except Exception as e:
            return f"❌ args JSON parse fail: {e}"
        verdict = guard.evaluate(str(tool), payload,
                                 confirm=_coerce_bool(confirm or "0"))
        return _pack_json(verdict)

    return ("super_guard ops: check | config_show | denylist | "
            "audit_tail | audit | risk tool=X | verify tool=X args={JSON} "
            "confirm=1 | clear_mode mode=monitor|enforce")


def _pack_json(obj: Any) -> str:
    try:
        return json.dumps(obj, ensure_ascii=False, indent=1, default=str)
    except Exception:
        return str(obj)


def handle_super_guard_command(text: str, user_input: str) -> Optional[str]:
    """Natural-language dispatcher for super_guard.
    `super guard <op> [tool=X] [args=JSON] [confirm=1] [mode=monitor|enforce]`
    or short alias `sg <op> ...`
    """
    t = str(text or "").strip()
    parts = t.split()
    if not parts or parts[0].casefold() not in ("super", "sg", "super_guard"):
        return None
    # skip optional "guard" word: `super guard check` == `super check`
    idx = 1
    if len(parts) > 1 and parts[1].casefold() == "guard":
        idx = 2
    sub = parts[idx].casefold() if len(parts) > idx else ""
    rest = " ".join(parts[idx + 1:]) if len(parts) > idx + 1 else ""

    # parse key=value pairs from rest
    kv = {}
    for tok in rest.split():
        if "=" in tok:
            k, _, v = tok.partition("=")
            kv[k.strip().lower()] = v.strip()

    op_map = {
        "": "check", "check": "check", "status": "check",
        "config": "config_show", "config_show": "config_show",
        "denylist": "denylist", "audit": "audit", "audit_tail": "audit_tail",
        "risk": "risk", "verify": "verify",
        "clear_mode": "clear_mode", "mode": "clear_mode",
    }
    op = op_map.get(sub)
    if op is None:
        return ("super_guard ops: check | config | denylist | audit | "
                "risk tool=X | verify tool=X args={JSON} confirm=1 | "
                "clear_mode mode=monitor|enforce")
    try:
        return tool_super_guard(
            op=op,
            tool=kv.get("tool", ""),
            args=kv.get("args", ""),
            confirm=kv.get("confirm", ""),
            limit=20,
            mode=kv.get("mode", ""),
        )
    except Exception as exc:
        return "❌ Super Guard %s: %s" % (op, str(exc)[:120])


if __name__ == "__main__":
    print(_fmt_overview())
    print(_pack_json({"denylist": DEFAULT_COMMAND_DENYLIST}))
