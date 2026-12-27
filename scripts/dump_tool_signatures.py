"""Dump the exact mismatch for every BAD_SIGNATURE tool: spec params vs callable.

No fixing here — only facts. Output tells us whether the schema or the function
should move, and whether the specs are declared or auto-derived.

Run: python scripts/dump_tool_signatures.py [tool ...]
"""
from __future__ import annotations

import inspect
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

BROKEN = [
    "create_agent_simulation", "create_babyagent_task", "create_software_company",
    "solve_issue", "create_aider_session", "create_cline_session",
    "create_stagehand_session", "crawl4ai_crawl", "langflow_run_flow",
    "erpnext_get_doc", "erpnext_create_doc", "erpnext_search",
    "firefly_create_account", "firefly_create_transaction", "firefly_create_budget",
    "firefly_create_category", "actual_create_account", "actual_create_transaction",
    "akaunting_create_invoice", "beancount_parse_file", "beancount_query",
    "lago_create_customer",
]


def main() -> int:
    from brain import tool_registry as tr

    tools = tr.TOOLS
    print(f"registry tools: {len(tools)}")
    names = sys.argv[1:] or BROKEN
    rows = []
    for name in names:
        spec = tools.get(name)
        if spec is None:
            print(f"\n{name}: NOT IN REGISTRY")
            continue
        fn = spec.get("func")
        params = list(spec.get("params") or [])
        meta = {k: v for k, v in spec.items() if not callable(v)}
        sig = None
        if callable(fn):
            try:
                sig = inspect.signature(fn)
            except (TypeError, ValueError):
                sig = None
        print(f"\n{name}")
        print(f"  module      : {getattr(fn, '__module__', '?')}")
        print(f"  qualname    : {getattr(fn, '__qualname__', '?')}")
        print(f"  spec params : {params}")
        print(f"  signature   : {sig}")
        if sig is not None:
            req = [p.name for p in sig.parameters.values()
                   if p.default is inspect.Parameter.empty
                   and p.kind in (p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY)]
            missing_in_spec = [p for p in req if p not in params]
            extra_in_spec = [p for p in params if p not in sig.parameters]
            print(f"  required-not-in-spec: {missing_in_spec}")
            print(f"  in-spec-not-accepted: {extra_in_spec}")
            rows.append({"tool": name, "module": getattr(fn, "__module__", ""),
                         "qualname": getattr(fn, "__qualname__", ""),
                         "spec_params": params, "required_not_in_spec": missing_in_spec,
                         "in_spec_not_accepted": extra_in_spec,
                         "desc": str(meta.get("desc", ""))[:160]})
    out = ROOT / "repo_sync" / "state" / "tool_signature_audit.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rows, indent=1), encoding="utf-8")
    print(f"\nwrote {out.relative_to(ROOT)} ({len(rows)} rows)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
