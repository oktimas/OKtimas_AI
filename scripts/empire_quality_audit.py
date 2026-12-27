#!/usr/bin/env python3
"""OKTIMAS quality audit v2 — honest measurement of errors, dead weight and stubs.

v1 produced nonsense ("15,933 orphans") because empire integration modules are
loaded *dynamically* by name (`importlib.import_module("brain.empire_" + slug +
"_integration")`), so their stems never appear as literal text.  v2 models that:

Reachability rules
    * a file is REACHABLE if its stem appears as an identifier anywhere, OR it
      matches a dynamic import family (`empire_*_integration`, `*_integration`)
      that the registry/canon enumerates, OR it is an entry point
    * only files that fail every rule are reported as orphans

Other checks
    * syntax errors (files that cannot compile at all)
    * empty / whitespace-only python files
    * byte-identical duplicate files (real waste, safe to quarantine)
    * TODO / FIXME / NotImplementedError in shipped (non-test, non-script) code
    * stub modules: every function returns a constant

Nothing is deleted here.  It writes machine + human reports.

Run: python scripts/empire_quality_audit.py [--json-only]
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BRAIN = ROOT / "brain"
DYNAMIC_FAMILIES = (
    re.compile(r"^empire_.+_integration$"),
    re.compile(r"^tool_.+$"),
)
ENTRY_POINTS = {"main", "__init__", "__main__", "conftest", "setup", "sitecustomize"}
OUT_JSON = ROOT / "repo_sync" / "state" / "quality_audit.json"
OUT_MD = ROOT / "docs" / "QUALITY_AUDIT_2026-12-18.md"


def read(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8", errors="ignore")
    except Exception:  # noqa: BLE001
        return ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json-only", action="store_true")
    args = ap.parse_args()

    roots = [BRAIN, ROOT / "tools", ROOT / "scripts", ROOT / "tests"]
    files: list[Path] = []
    for r in roots:
        if r.exists():
            files.extend(sorted(r.rglob("*.py")))
    print(f"scanning {len(files)} python files under brain/ tools/ scripts/ tests/")

    syntax, empty = [], []
    by_hash: dict[str, list[str]] = defaultdict(list)
    todos = []
    stubs = []

    for p in files:
        rel = str(p.relative_to(ROOT)).replace("\\", "/")
        text = read(p)
        if not text.strip():
            empty.append(rel)
            continue
        by_hash[hashlib.sha256(text.encode()).hexdigest()].append(rel)
        try:
            tree = ast.parse(text)
        except SyntaxError as exc:
            syntax.append({"file": rel, "error": f"{exc.msg} (line {exc.lineno})"})
            continue
        hits = len(re.findall(r"\bTODO\b|\bFIXME\b|NotImplementedError", text))
        if hits and not rel.startswith(("tests/", "scripts/")):
            todos.append({"file": rel, "hits": hits})
        funcs = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        if funcs:
            const = 0
            for fn in funcs:
                body = [n for n in fn.body if not isinstance(n, ast.Expr)]
                if len(body) == 1 and isinstance(body[0], ast.Return) and \
                        isinstance(body[0].value, ast.Constant):
                    const += 1
            if const == len(funcs):
                stubs.append(rel)

    # ---- reachability (v2) -------------------------------------------------
    ident_re = re.compile(r"[A-Za-z_][A-Za-z0-9_]{2,90}")
    mentions: Counter[str] = Counter()
    for p in files:
        mentions.update(ident_re.findall(read(p)))
    for extra in (ROOT / "main.py", BRAIN / "tool_registry.py",
                  BRAIN / "programme_canon.py", BRAIN / "empire_repos.py"):
        if extra.exists():
            mentions.update(ident_re.findall(read(extra)))

    orphans = []
    for p in files:
        if p.parent != BRAIN:
            continue
        stem = p.stem
        if stem in ENTRY_POINTS:
            continue
        if any(rx.match(stem) for rx in DYNAMIC_FAMILIES):
            continue
        if mentions.get(stem, 0) <= 1:
            orphans.append(str(p.relative_to(ROOT)).replace("\\", "/"))

    dup_groups = [{"count": len(v), "size_kb": round(
        Path(ROOT / v[0]).stat().st_size / 1024, 1), "files": v[:6]}
        for k, v in by_hash.items() if len(v) > 1]
    dup_groups.sort(key=lambda d: -d["count"] * d["size_kb"])

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "files_scanned": len(files),
        "syntax_errors": syntax,
        "empty_files": empty,
        "duplicate_groups": dup_groups[:60],
        "duplicate_files_total": sum(d["count"] for d in dup_groups),
        "todo_files": sorted(todos, key=lambda d: -d["hits"])[:60],
        "todo_total": sum(d["hits"] for d in todos),
        "stub_modules": stubs[:100],
        "stub_total": len(stubs),
        "orphan_candidates": orphans,
        "orphan_total": len(orphans),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=1), encoding="utf-8")

    if not args.json_only:
        lines = [
            "# OKTIMAS Quality Audit — v2 (2026-12-18)",
            "",
            "Generated by `scripts/empire_quality_audit.py`. Evidence only — nothing",
            "is deleted by this script.",
            "",
            f"- files scanned: **{len(files)}**",
            f"- syntax errors: **{len(syntax)}**",
            f"- empty python files: **{len(empty)}**",
            f"- byte-identical duplicate files: **{payload['duplicate_files_total']}** "
            f"in {len(dup_groups)} groups",
            f"- TODO/FIXME/NotImplemented in shipped code: **{payload['todo_total']}**",
            f"- constant-return stub modules: **{len(stubs)}**",
            f"- true orphan candidates: **{len(orphans)}**",
            "",
            "## Syntax errors (must fix)", "",
        ]
        lines += [f"- `{s['file']}` — {s['error']}" for s in syntax] or ["- none"]
        lines += ["", "## Empty files (delete)", ""]
        lines += [f"- `{f}`" for f in empty] or ["- none"]
        lines += ["", "## Duplicate file groups (biggest waste first)", ""]
        for d in dup_groups[:15]:
            lines.append(f"- **{d['count']} copies**, {d['size_kb']} KB each — "
                         + ", ".join(f"`{f}`" for f in d["files"][:3]))
        if not dup_groups:
            lines.append("- none")
        lines += ["", "## TODO / FIXME in shipped code", ""]
        lines += [f"- `{d['file']}` — {d['hits']}" for d in payload["todo_files"][:20]] or ["- none"]
        lines += ["", "## Orphan candidates", ""]
        lines += [f"- `{o}`" for o in orphans[:60]] or ["- none"]
        OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"syntax={len(syntax)} empty={len(empty)} dup_files={payload['duplicate_files_total']} "
          f"todos={payload['todo_total']} stubs={len(stubs)} orphans={len(orphans)}")
    print(f"wrote {OUT_JSON.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
