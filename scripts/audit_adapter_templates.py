#!/usr/bin/env python3
"""Scan brain/empire_*_integration.py and classify template vs hand-written.

A file is TEMPLATE when its AST defines exactly the five contract functions
(is_<id>_available, <id>_get_info, <id>_memory_add, <id>_memory_search,
<id>_run), imports `brain.empire_repos` + `brain.repo_bridge`, and calls
`_er.run_op(SPEC, op, **kwargs)`.  Anything else (extra functions, different
imports, real logic) is HAND-WRITTEN and must never be replaced by the factory.

    python scripts/audit_adapter_templates.py --json docs/ADAPTER_TEMPLATES.json
"""
from __future__ import annotations

import argparse
import ast
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BRAIN = ROOT / "brain"


def ident_from_name(name: str) -> str:
    return name[len("empire_"):-len("_integration.py")]


def contract_names(ident: str) -> set[str]:
    return {"is_%s_available" % ident, "%s_get_info" % ident,
            "%s_memory_add" % ident, "%s_memory_search" % ident,
            "%s_run" % ident}


def classify(path: Path) -> dict:
    ident = ident_from_name(path.name)
    try:
        text = path.read_text(encoding="utf-8")
    except Exception as exc:
        return {"file": path.name, "ident": ident, "kind": "unreadable",
                "reason": "%s: %s" % (type(exc).__name__, exc)}
    try:
        tree = ast.parse(text)
    except SyntaxError as exc:
        return {"file": path.name, "ident": ident, "kind": "syntax-error",
                "reason": str(exc)[:160]}
    funcs = {n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    classes = [n.name for n in tree.body if isinstance(n, ast.ClassDef)]
    imports = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            if node.module in ("brain.empire_repos", "brain.repo_bridge"):
                imports.add(node.module)
            elif node.module == "brain":
                # `from brain import empire_repos as _er` / `repo_bridge`
                for alias in node.names:
                    if alias.name in ("empire_repos", "repo_bridge"):
                        imports.add("brain." + alias.name)
                    else:
                        imports.add("brain." + alias.name)
            elif node.module and node.module.startswith("brain."):
                imports.add(node.module)
        elif isinstance(node, ast.Import):
            for a in node.names:
                if a.name.startswith("brain."):
                    imports.add(a.name)
    expected = contract_names(ident)
    extra_funcs = sorted(funcs - expected)
    missing_funcs = sorted(expected - funcs)
    has_run_op = "_er.run_op(SPEC" in text or ".run_op(SPEC" in text
    is_template = (not classes and not extra_funcs and not missing_funcs
                   and {"brain.empire_repos", "brain.repo_bridge"} <= imports
                   and has_run_op)
    kind = "template" if is_template else "hand-written"
    reason = ""
    if not is_template:
        bits = []
        if classes:
            bits.append("classes=%s" % classes[:3])
        if extra_funcs:
            bits.append("extra_funcs=%s" % extra_funcs[:5])
        if missing_funcs:
            bits.append("missing_funcs=%s" % missing_funcs[:5])
        if not has_run_op:
            bits.append("no _er.run_op(SPEC,...)")
        reason = "; ".join(bits) or "imports differ: %s" % sorted(imports)
    return {"file": path.name, "ident": ident, "kind": kind, "reason": reason,
            "bytes": len(text)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=str(ROOT / "docs" / "ADAPTER_TEMPLATES.json"))
    ap.add_argument("--workers", type=int, default=24)
    args = ap.parse_args()
    paths = sorted(BRAIN.glob("empire_*_integration.py"))
    rows = []
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        for i, row in enumerate(pool.map(classify, paths), 1):
            rows.append(row)
            if i % 2000 == 0:
                print("  scanned %d/%d" % (i, len(paths)), flush=True)
    template = [r for r in rows if r["kind"] == "template"]
    hand = [r for r in rows if r["kind"] not in ("template",)]
    summary = {"total": len(rows), "template": len(template),
               "hand_written": len(hand),
               "template_bytes": sum(r.get("bytes", 0) for r in template),
               "hand_written_sample": hand[:30]}
    Path(args.json).write_text(
        json.dumps({"summary": summary, "rows": rows}, indent=1, ensure_ascii=False),
        encoding="utf-8")
    # Keep the factory's custom-adapter whitelist in sync: only files that are
    # NOT the generated template may shadow the factory.
    custom_path = BRAIN / "data" / "_custom_empire_adapters.json"
    custom_path.parent.mkdir(parents=True, exist_ok=True)
    custom = sorted({r["ident"] for r in hand if r.get("kind") == "hand-written"})
    custom_path.write_text(json.dumps(
        {"idents": custom,
         "generated_by": "scripts/audit_adapter_templates.py",
         "note": "idents whose adapter file is custom (non-template); the factory "
                 "never shadows these. Re-run the audit after adding a custom adapter."},
        indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
