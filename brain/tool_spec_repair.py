"""Repair tool specs so the advertised params match the real callable signature.

Why (measured 2026-12-18, `scripts/tool_census.py`):
    22 tools were advertised as callable but could not be called —
    `erpnext_get_doc` advertised a `fields` param its function never accepts,
    `create_aider_session` forgot to advertise its two required params, and so
    on. An agent that trusts the registry then hits a TypeError.

Design rules:
  * only the 22 known-broken names are touched (no startup cost, no surprises);
  * the corrected param list is COMPUTED from the resolved function signature —
    never hand-typed, so it cannot drift;
  * kept params  = declared ∩ accepted  (or all declared when the function has **kwargs);
  * added params = required parameters the spec forgot;
  * the full before/after is recorded to `repo_sync/state/tool_spec_repair.json`.

Run standalone (report only):
    python -m brain.tool_spec_repair
"""
from __future__ import annotations

import inspect
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "repo_sync" / "state" / "tool_spec_repair.json"

BROKEN: tuple[str, ...] = (
    "create_agent_simulation", "create_babyagent_task", "create_software_company",
    "solve_issue", "create_aider_session", "create_cline_session",
    "create_stagehand_session", "crawl4ai_crawl", "langflow_run_flow",
    "erpnext_get_doc", "erpnext_create_doc", "erpnext_search",
    "firefly_create_account", "firefly_create_transaction",
    "firefly_create_budget", "firefly_create_category",
    "actual_create_account", "actual_create_transaction",
    "akaunting_create_invoice", "beancount_parse_file", "beancount_query",
    "lago_create_customer",
)


def _resolve(fn: Any) -> Any:
    """Unwrap the registry's LazyCallable without triggering a hard import error."""
    resolver = getattr(fn, "_resolve", None)
    if callable(resolver):
        try:
            return resolver()
        except Exception:  # noqa: BLE001
            return None
    return fn


def corrected_params(spec: Dict[str, Any]) -> List[str] | None:
    """The param list the function can actually honour, or None if unchanged."""
    fn = _resolve(spec.get("func"))
    if not callable(fn):
        return None
    try:
        sig = inspect.signature(fn)
    except (TypeError, ValueError):
        return None

    accepted, has_kwargs, required = set(), False, []
    for p in sig.parameters.values():
        if p.kind in (p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY):
            accepted.add(p.name)
            if p.default is p.empty:
                required.append(p.name)
        elif p.kind == p.VAR_KEYWORD:
            has_kwargs = True

    declared = list(spec.get("params") or [])
    if has_kwargs:
        kept = list(declared)                      # **kwargs accepts anything
    else:
        kept = [p for p in declared if p in accepted]
    added = [r for r in required if r not in kept]
    final = kept + added
    return final if final != declared else None


def apply(tools: Dict[str, Dict[str, Any]], record: bool = True) -> Dict[str, Any]:
    """Align the known-broken specs in-place. Returns a summary dict."""
    fixed, unchanged, missing = {}, [], []
    for name in BROKEN:
        spec = tools.get(name)
        if spec is None:
            missing.append(name)
            continue
        new = corrected_params(spec)
        if new is None:
            unchanged.append(name)
            continue
        fixed[name] = {"before": list(spec.get("params") or []), "after": new}
        spec["params"] = new

    summary = {"fixed": fixed, "unchanged": unchanged, "missing": missing,
               "count": len(fixed)}
    if record:
        try:
            LEDGER.parent.mkdir(parents=True, exist_ok=True)
            previous = {}
            if LEDGER.exists():
                try:
                    previous = json.loads(LEDGER.read_text(encoding="utf-8"))
                except Exception:  # noqa: BLE001
                    previous = {}
            previous["last_run"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            previous["last_summary"] = summary
            LEDGER.write_text(json.dumps(previous, indent=1, ensure_ascii=False), encoding="utf-8")
        except OSError:
            pass
    return summary


def main() -> int:
    from brain.tool_registry import TOOLS

    summary = apply(TOOLS, record=False)
    print(f"broken listed : {len(BROKEN)}")
    print(f"fixed         : {summary['count']}")
    print(f"already ok    : {len(summary['unchanged'])}")
    print(f"absent        : {len(summary['missing'])} {summary['missing']}")
    for name, delta in summary["fixed"].items():
        print(f"  {name:34s} {delta['before']} -> {delta['after']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
