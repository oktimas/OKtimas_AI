# -*- coding: utf-8 -*-
"""Audit the legacy root-level `*_integration.py` files.

Question: are those ~300 root modules still part of OKTIMAS, or are they dead
duplicates of the native `brain/empire_*_integration.py` modules?

Evidence collected:
  * count and total size of root `*_integration.py`
  * which of them are imported by brain/ or tools/ (text scan, no imports)
  * which are shadowed by a native brain counterpart (same repo slug)
  * suggested verdict per file: LIVE / DUPLICATE / UNREFERENCED

Read-only.  Writes brain/data/root_integration_audit.json.

    python scripts/audit_root_integrations.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCAN_DIRS = ["brain", "tools", "tests", "scripts", "api", "lib", "retrieval",
             "communication", "security", "monitoring", "benchmarks"]


def main() -> int:
    files = sorted(p for p in ROOT.glob("*_integration.py") if p.is_file())
    # build the corpus of code that could import them
    corpus = []
    for name in ("main.py", "config.py", "always_on.pyw", "OKTIMAS_Desktop.pyw",
                 "dashboard_run.pyw", "chat_window.py", "knowledge_graph.py"):
        path = ROOT / name
        if path.is_file():
            corpus.append((path.name, path.read_text(encoding="utf-8", errors="replace")))
    for rel in SCAN_DIRS:
        base = ROOT / rel
        if not base.is_dir():
            continue
        for path in base.rglob("*.py"):
            if "__pycache__" in path.parts:
                continue
            try:
                corpus.append((str(path.relative_to(ROOT)),
                               path.read_text(encoding="utf-8", errors="replace")))
            except OSError:
                continue

    native = {p.stem for p in (ROOT / "brain").glob("empire_*_integration.py")}
    rows = []
    for path in files:
        stem = path.stem
        token_re = re.compile(r"\b%s\b" % re.escape(stem))
        refs = [name for name, text in corpus if token_re.search(text)]
        # a native brain counterpart is "empire_<owner>_<repo>_integration"
        slug_tokens = [t for t in stem.replace("_integration", "").split("_") if t]
        twin = next((n for n in native
                     if all(t.lower() in n.lower() for t in slug_tokens[-2:])), "")
        verdict = ("LIVE" if refs else ("DUPLICATE" if twin else "UNREFERENCED"))
        rows.append({"file": path.name, "bytes": path.stat().st_size,
                     "refs": refs[:5], "twin": twin, "verdict": verdict})

    summary = {}
    for row in rows:
        summary[row["verdict"]] = summary.get(row["verdict"], 0) + 1
    out = {"root_files": len(rows), "total_bytes": sum(r["bytes"] for r in rows),
           "summary": summary, "files": rows,
           "by_module_scan": {"files_scanned": len(corpus)}}
    path = ROOT / "brain" / "data" / "root_integration_audit.json"
    path.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print("root *_integration.py: %d files, %.2f MB" % (len(rows), out["total_bytes"] / 1048576.0))
    print("corpus scanned: %d files" % len(corpus))
    print("verdicts: %s" % summary)
    for row in rows[:25]:
        print("  %-10s %-52s refs=%s twin=%s" % (row["verdict"], row["file"],
                                                 ",".join(row["refs"][:2]) or "-",
                                                 row["twin"] or "-"))
    print("json ->", path.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
