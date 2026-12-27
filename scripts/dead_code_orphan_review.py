"""Review the 135 orphan modules with evidence, not guesses.

For each unreachable top-level module with no `__main__` block we collect:
  * string references anywhere in the active tree (dynamic dispatch),
  * import references in tests/scripts,
  * size of the module,
  * how many public functions/classes it exposes,
and then recommend: dynamic_ref / keep_cli / register_candidate / quarantine_candidate.

Read-only. Writes docs/DEAD_CODE_ORPHAN_REVIEW.md.
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(BASE / "scripts"))

from dead_code_triage import classify, path_of  # noqa: E402

SCAN_DIRS = ["brain", "tools", "scripts", "tests"]
SCAN_FILES = ["main.py", "config.py", "always_on.pyw", "OKTIMAS_Desktop.pyw",
              "dashboard_run.pyw"]


def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def public_api(src: str) -> tuple[int, int]:
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return 0, 0
    funcs = sum(1 for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)))
    classes = sum(1 for n in tree.body if isinstance(n, ast.ClassDef))
    return funcs, classes


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", default="D:/tmp/dead3.json")
    ap.add_argument("--md", default=str(BASE / "docs" / "DEAD_CODE_ORPHAN_REVIEW.md"))
    ap.add_argument("--json", default="",
                    help="write quarantine candidates for quarantine_dead_modules.py")
    args = ap.parse_args()

    data = json.load(open(args.report, encoding="utf-8"))
    buckets = classify(data.get("unreachable_modules", []))
    orphans = buckets["orphan"]

    # one pass over the active tree, cached as text
    corpus: list[tuple[str, str]] = []
    for d in SCAN_DIRS:
        for p in (BASE / d).rglob("*.py"):
            if "_archive" in str(p) or "_quarantine" in str(p):
                continue
            corpus.append((str(p.relative_to(BASE)).replace(os.sep, "/"), read(p)))
    for name in SCAN_FILES:
        p = BASE / name
        if p.exists():
            corpus.append((name, read(p)))

    rows = []
    for mod in orphans:
        rel = mod.replace(".", "/") + ".py"
        p = Path(path_of(mod))
        src = read(p) if p.is_file() else ""
        funcs, classes = public_api(src)
        # dynamic string reference (module path or slug)
        slug = mod.split(".")[-1].removesuffix("_integration")
        dyn = [name for name, text in corpus
               if name.replace(os.sep, "/") != rel and (
                   mod in text or f'"{slug}_integration"' in text
                   or f"'{slug}_integration'" in text)]
        if dyn:
            rec = "dynamic_ref"
        elif len(src.splitlines()) < 40 and funcs + classes <= 2:
            rec = "quarantine_candidate"
        elif funcs + classes == 0:
            rec = "quarantine_candidate"
        else:
            rec = "review_manual"
        rows.append({"mod": mod, "lines": len(src.splitlines()),
                     "funcs": funcs, "classes": classes,
                     "refs": dyn[:3], "rec": rec})

    from collections import Counter
    tally = Counter(r["rec"] for r in rows)
    print("orphans:", len(rows), dict(tally))

    with open(args.md, "w", encoding="utf-8") as fh:
        fh.write("# DEAD CODE — ORPHAN REVIEW\n\n")
        fh.write(f"Orphans reviewed: **{len(rows)}** (top-level, no `__main__`, "
                 f"not statically reachable).\n\n")
        fh.write("| recommendation | count |\n|---|---:|\n")
        for k in ("dynamic_ref", "review_manual", "quarantine_candidate"):
            fh.write(f"| {k} | {tally.get(k, 0)} |\n")
        fh.write("\n`dynamic_ref` = module name string mila kisi active file me, "
                 "isko quarantine NAHI karna.\n\n")
        fh.write("| module | lines | functions | classes | evidence | recommendation |\n")
        fh.write("|---|---:|---:|---:|---|---|\n")
        for r in sorted(rows, key=lambda x: (x["rec"], -x["lines"])):
            ev = ", ".join(r["refs"]) if r["refs"] else "-"
            fh.write(f'| `{r["mod"]}` | {r["lines"]} | {r["funcs"]} | {r["classes"]} '
                     f'| {ev} | {r["rec"]} |\n')
    print("wrote", args.md)

    if args.json:
        payload = {
            "source": str(args.report),
            "quarantine_modules": [r["mod"] for r in rows
                                   if r["rec"] == "quarantine_candidate"],
            "review_manual": [r["mod"] for r in rows
                              if r["rec"] == "review_manual"],
            "dynamic_ref": [r["mod"] for r in rows
                            if r["rec"] == "dynamic_ref"],
        }
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2, ensure_ascii=False)
        print("wrote", args.json,
              f"({len(payload['quarantine_modules'])} quarantine candidates)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
