# -*- coding: utf-8 -*-
"""Resolve the real signature of every BAD_SIGNATURE tool and propose the fix.

Read-only diagnosis -> writes brain/data/tool_param_fixes.json:

    {tool: {"params": [...], "module": "...", "function": "...",
            "added": [...], "removed": [...], "var_kw": bool}}

Rule (same as scripts/tool_census.py):
  * declared params must be accepted by the function (unless it takes **kwargs)
  * every required positional/keyword param must be declared

    python scripts/diagnose_tool_signatures.py
"""
from __future__ import annotations

import argparse
import inspect
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

BAD = [
    "create_agent_simulation", "create_babyagent_task", "create_software_company",
    "solve_issue", "create_aider_session", "create_cline_session",
    "create_stagehand_session", "crawl4ai_crawl", "langflow_run_flow",
    "erpnext_get_doc", "erpnext_create_doc", "erpnext_search",
    "firefly_create_account", "firefly_create_transaction",
    "firefly_create_budget", "firefly_create_category",
    "actual_create_account", "actual_create_transaction",
    "akaunting_create_invoice", "beancount_parse_file", "beancount_query",
    "lago_create_customer",
]


def resolve(spec):
    """Resolve a lazy tool to the real function (same path the census uses)."""
    target = spec.get("func")
    for _ in range(4):
        if target is None:
            return None
        if hasattr(target, "_resolve") and hasattr(target, "_module"):
            try:
                target = target._resolve()
                continue
            except Exception:
                return None
        inner = getattr(target, "func", None)
        if inner is not None and callable(inner):
            target = inner
            continue
        return target
    return target


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=str(ROOT / "brain" / "data" / "tool_param_fixes.json"))
    args = ap.parse_args()
    from brain.tool_registry import TOOLS
    fixes = {}
    for name in BAD:
        spec = TOOLS.get(name)
        if not spec:
            print("%-30s NOT IN REGISTRY" % name)
            continue
        declared = [p for p in (spec.get("params") or [])]
        fn = resolve(spec)
        row = {"tool": name, "declared": declared,
               "module": getattr(fn, "__module__", ""),
               "function": getattr(fn, "__name__", "")}
        try:
            sig = inspect.signature(fn)
        except Exception as exc:  # noqa: BLE001
            row.update({"error": "%s: %s" % (type(exc).__name__, exc), "params": declared})
            fixes[name] = row
            print("%-30s SIGNATURE UNAVAILABLE %s" % (name, row["error"]))
            continue
        accepted, required, var_kw = [], [], False
        for p in sig.parameters.values():
            if p.kind in (p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY):
                accepted.append(p.name)
                if p.default is p.empty:
                    required.append(p.name)
            elif p.kind == p.VAR_KEYWORD:
                var_kw = True
        if var_kw:
            new_params = list(declared) + [r for r in required if r not in declared]
        else:
            new_params = [p for p in declared if p in accepted]
            new_params += [r for r in required if r not in new_params]
        added = [p for p in new_params if p not in declared]
        removed = [p for p in declared if p not in new_params]
        row.update({"accepted": accepted, "required": required, "var_kw": var_kw,
                    "params": new_params, "added": added, "removed": removed})
        fixes[name] = row
        print("%-30s added=%-40s removed=%s" % (name, ",".join(added) or "-",
                                                ",".join(removed) or "-"))
    Path(args.json).write_text(json.dumps(fixes, indent=1, ensure_ascii=False), encoding="utf-8")
    print("\n%d tools diagnosed -> %s" % (len(fixes), Path(args.json).relative_to(ROOT)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
