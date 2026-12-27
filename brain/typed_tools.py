"""Typed tool contracts for OKTIMAS — schema, timeout, tier, audit.

Why this module: `brain.tool_registry` validates *parameter names* for ~23k
tools; it does not know the type of a parameter, does not enforce a wall-clock
timeout, and does not carry a machine-readable consequence tier.  This module is
the typed path used by new tools and available to the agent as the
`typed_tools` registry tool:

    Param(name, kind, required, choices, minimum, maximum)
    ToolSpec(name, handler, params, tier, timeout_s, description)
    validate(spec, kwargs)          -> list[str]  (empty = valid)
    call("tool", approved=False, **kwargs) -> dict

Tiers follow the project's Trust & Control Core: 0 read-only, 1 reversible,
2 sensitive (needs explicit `approved=True`), 3 critical (needs `approved=True`
and `second_approval=True`).  Every refused or executed call is written to the
structured event log when `brain.obslog` is available; a logging failure can
never break a tool.

No third-party dependency.  Handlers run in a worker thread so a hung handler
returns a timeout result instead of freezing the agent loop (the thread itself
cannot be force-killed in Python — documented, not hidden).
"""
from __future__ import annotations

import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeout
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Sequence

__all__ = ["Param", "ToolSpec", "REGISTRY", "register", "validate", "call",
           "describe", "tool_typed_tools", "typed_error"]

_KINDS = {str: "str", int: "int", float: "float", bool: "bool",
          list: "list", dict: "dict"}
_LOCK = threading.Lock()
_POOL = ThreadPoolExecutor(max_workers=4, thread_name_prefix="typed-tool")


@dataclass(frozen=True)
class Param:
    name: str
    kind: type = str
    required: bool = True
    choices: Sequence[str] = ()
    minimum: float | None = None
    maximum: float | None = None

    def check(self, value: Any) -> str | None:
        expected = _KINDS.get(self.kind, getattr(self.kind, "__name__", "value"))
        # bool is a subclass of int in Python; keep the distinction honest.
        # ints are accepted for float params because JSON has one number type.
        if self.kind is int and isinstance(value, bool):
            return "%s must be int, got bool" % self.name
        if self.kind is float and isinstance(value, int) and not isinstance(value, bool):
            value = float(value)
            if self.choices and value not in self.choices:
                return "%s must be one of %s" % (self.name, list(self.choices))
            if self.minimum is not None and value < self.minimum:
                return "%s must be >= %s" % (self.name, self.minimum)
            if self.maximum is not None and value > self.maximum:
                return "%s must be <= %s" % (self.name, self.maximum)
            return None
        if not isinstance(value, self.kind):
            return "%s must be %s, got %s" % (self.name, expected, type(value).__name__)
        if self.choices and value not in self.choices:
            return "%s must be one of %s" % (self.name, list(self.choices))
        if self.minimum is not None and value < self.minimum:
            return "%s must be >= %s" % (self.name, self.minimum)
        if self.maximum is not None and value > self.maximum:
            return "%s must be <= %s" % (self.name, self.maximum)
        return None


@dataclass
class ToolSpec:
    name: str
    handler: Callable[..., Any]
    params: List[Param] = field(default_factory=list)
    tier: int = 0
    timeout_s: float = 10.0
    description: str = ""


REGISTRY: Dict[str, ToolSpec] = {}


def register(spec: ToolSpec, replace: bool = False) -> ToolSpec:
    with _LOCK:
        if spec.name in REGISTRY and not replace:
            raise ValueError("tool already registered: %s" % spec.name)
        REGISTRY[spec.name] = spec
    return spec


def validate(spec: ToolSpec, kwargs: Dict[str, Any]) -> List[str]:
    """Return a list of human-readable problems (empty list = valid)."""
    errors: List[str] = []
    known = {p.name: p for p in spec.params}
    for key in kwargs:
        if key not in known:
            errors.append("unsupported argument: %s" % key)
    for p in spec.params:
        if p.name not in kwargs:
            if p.required:
                errors.append("missing required argument: %s" % p.name)
            continue
        problem = p.check(kwargs[p.name])
        if problem:
            errors.append(problem)
    return errors


def _audit(event: str, payload: Dict[str, Any]) -> None:
    try:
        from brain import obslog
        obslog.log_event(event, **payload)
    except Exception:
        pass  # audit must never break execution


def _refusal(spec: ToolSpec, reason: str, **extra: Any) -> Dict[str, Any]:
    out = {"ok": False, "tool": spec.name, "tier": spec.tier, "error": reason,
           "allowed": False}
    out.update(extra)
    _audit("typed_tool.refused", {"tool": spec.name, "tier": spec.tier,
                                  "reason": reason})
    return out


def call(name: str, approved: bool = False, second_approval: bool = False,
         **kwargs: Any) -> Dict[str, Any]:
    """Validate, gate by tier, run with a timeout, and audit the outcome."""
    spec = REGISTRY.get(name)
    if spec is None:
        return {"ok": False, "tool": name, "error": "unknown typed tool",
                "known": sorted(REGISTRY)}
    errors = validate(spec, kwargs)
    if errors:
        return _refusal(spec, "invalid arguments", errors=errors)
    if spec.tier >= 2 and not approved:
        return _refusal(spec, "approval required for tier %d" % spec.tier,
                        approval_required=True)
    if spec.tier >= 3 and not second_approval:
        return _refusal(spec, "second approval required for tier 3",
                        second_approval_required=True)

    started = time.time()
    future = _POOL.submit(spec.handler, **kwargs)
    try:
        result = future.result(timeout=spec.timeout_s)
        ok = True
        error = None
    except FutureTimeout:
        result, ok = None, False
        error = "timeout after %.1fs" % spec.timeout_s
    except Exception as exc:  # noqa: BLE001 - handler errors are data, not crashes
        result, ok = None, False
        error = "%s: %s" % (type(exc).__name__, exc)
    elapsed = round(time.time() - started, 4)
    out = {"ok": ok, "tool": name, "tier": spec.tier, "elapsed_s": elapsed,
           "result": result}
    if error:
        out["error"] = error
    _audit("typed_tool.call" if ok else "typed_tool.error",
           {"tool": name, "tier": spec.tier, "elapsed_s": elapsed,
            "error": error or ""})
    return out


def describe(name: str = "") -> Dict[str, Any]:
    items = [REGISTRY[name]] if name and name in REGISTRY else list(REGISTRY.values())
    return {"ok": True, "count": len(items), "tools": [
        {"name": s.name, "tier": s.tier, "timeout_s": s.timeout_s,
         "description": s.description,
         "params": [{"name": p.name, "type": _KINDS.get(p.kind, str(p.kind)),
                     "required": p.required, "choices": list(p.choices)}
                    for p in s.params]}
        for s in items]}


def typed_error(tool_name: str, kwargs: Dict[str, Any]) -> str | None:
    """Hook for brain.tool_registry: typed validation when a spec exists."""
    spec = REGISTRY.get(tool_name)
    if spec is None:
        return None
    errors = validate(spec, kwargs)
    return "; ".join(errors) if errors else None


# --------------------------------------------------------------------------- #
# built-in typed tools (small, real, no side effects outside the process)
# --------------------------------------------------------------------------- #
def _echo(text: str) -> str:
    return text


def _add(a: float, b: float) -> float:
    return a + b


def _sleep(seconds: float) -> str:
    time.sleep(seconds)
    return "slept %.2fs" % seconds


register(ToolSpec("typed_echo", _echo, [Param("text", str)],
                  tier=0, description="Echo text back (typed smoke test)."))
register(ToolSpec("typed_add", _add,
                  [Param("a", float), Param("b", float)],
                  tier=0, description="Add two numbers."))
register(ToolSpec("typed_sleep", _sleep,
                  [Param("seconds", float, minimum=0, maximum=30)],
                  tier=0, timeout_s=1.0,
                  description="Sleep N seconds; demonstrates timeout enforcement."))


# --------------------------------------------------------------------------- #
# typed schemas for the seven-skill registry tools
#
# These mirror the registry entries so `brain.tool_registry.validate_tool_arguments`
# enforces types/choices for real agent calls (not just for typed_tools.call).
# Every parameter is optional so a default call (e.g. action="stats") stays valid.
# --------------------------------------------------------------------------- #
def _mirror_registry(name: str, params: List[Param], description: str,
                     timeout_s: float = 30.0) -> None:
    def handler(**kwargs: Any) -> Any:
        from brain import tool_registry
        return tool_registry.run_tool(name, **kwargs)

    register(ToolSpec(name, handler, params, tier=0, timeout_s=timeout_s,
                      description=description), replace=True)


_OPT = False
_mirror_registry("kb", [
    Param("action", str, _OPT), Param("name", str, _OPT), Param("text", str, _OPT),
    Param("document_id", str, _OPT), Param("source", str, _OPT),
    Param("query", str, _OPT), Param("workspace_id", str, _OPT),
    Param("k", int, _OPT, minimum=1, maximum=20), Param("user_id", str, _OPT),
], "Knowledge base: add/search/delete/sources/stats.")
_mirror_registry("run_budget", [
    Param("action", str, _OPT), Param("steps", str, _OPT),
    Param("max_steps", int, _OPT, minimum=1, maximum=1000),
    Param("max_seconds", float, _OPT, minimum=0.1, maximum=3600),
    Param("max_tool_calls", int, _OPT, minimum=1, maximum=10000),
], "Bounded planning: status/plan/simulate.")
_mirror_registry("modalities", [
    Param("action", str, _OPT), Param("modality", str, _OPT),
    Param("path", str, _OPT), Param("text", str, _OPT),
], "Modality capability probe.")
_mirror_registry("rate_limit", [
    Param("action", str, _OPT), Param("key", str, _OPT),
    Param("cost", float, _OPT, minimum=0.0001),
    Param("capacity", float, _OPT, minimum=1),
    Param("refill_per_s", float, _OPT, minimum=0),
], "Token-bucket limiter.")
_mirror_registry("authz", [
    Param("action", str, _OPT), Param("user_id", str, _OPT),
    Param("roles", str, _OPT), Param("workspace_id", str, _OPT),
    Param("op", str, _OPT), Param("resource_owner", str, _OPT),
    Param("api_key", str, _OPT),
], "Authorization policy: check/issue/verify/roles.")
_mirror_registry("obslog", [
    Param("action", str, _OPT), Param("event", str, _OPT), Param("level", str, _OPT),
    Param("data", str, _OPT), Param("limit", int, _OPT, minimum=1, maximum=500),
], "Privacy-conscious structured event log.")
_mirror_registry("typed_tools", [
    Param("action", str, _OPT), Param("tool", str, _OPT), Param("payload", str, _OPT),
    Param("approved", bool, _OPT), Param("second_approval", bool, _OPT),
], "Typed tool contracts: list/schema/call.")
_mirror_registry("platform_claim", [
    Param("action", str, _OPT), Param("list_id", str, _OPT),
    Param("owner", str, _OPT), Param("ttl_hours", float, _OPT, minimum=0.1,
                                     maximum=168),
    Param("note", str, _OPT), Param("include_expired", bool, _OPT),
], "Cross-session claims for shared list ids.")
_mirror_registry("disk_guard", [
    Param("action", str, _OPT),
    Param("min_gb", float, _OPT, minimum=0, maximum=1000),
    Param("path", str, _OPT),
], "Disk-space policy and stable work-drive choice.")


def tool_typed_tools(action: str = "list", tool: str = "", payload: str = "",
                     approved: bool = False,
                     second_approval: bool = False) -> Dict[str, Any]:
    """Registry entry: list | schema <tool> | call <tool> with JSON payload."""
    act = str(action or "list").strip().lower()
    if act in ("list", "status"):
        return describe()
    if act in ("schema", "info"):
        if tool not in REGISTRY:
            return {"ok": False, "error": "unknown typed tool", "known": sorted(REGISTRY)}
        return describe(tool)
    if act == "call":
        try:
            kwargs = json.loads(payload) if payload else {}
        except json.JSONDecodeError as exc:
            return {"ok": False, "error": "payload must be JSON: %s" % exc}
        if not isinstance(kwargs, dict):
            return {"ok": False, "error": "payload must be a JSON object"}
        return call(tool, approved=approved, second_approval=second_approval,
                    **kwargs)
    return {"ok": False, "error": "action: list | schema | call"}
