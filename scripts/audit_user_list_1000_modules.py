# -*- coding: utf-8 -*-
"""1000-list: REAL integration coverage (native module + tool registry), not just cards.

Card dekhta hai ke repo ka evidence hai; ye script dekhta hai ke OKTIMAS us
capability ko call kar sakta hai ya nahi:

  1. slug canonical programme me hai? (brain.programme_canon.canonical_set)
  2. brain/empire_<ident>_integration.py file mojood hai?
  3. module import hota hai? (asli import, sirf file check nahi)
  4. contract complete hai? (is_x_available / x_get_info / x_memory_add /
     x_memory_search / x_run)
  5. tool registry (brain.empire_repos.tools()) me entry hai?

Writes
  docs/USER_LIST_1000_MODULE_AUDIT_2026-12-16.md
  docs/repo_queue_parts/worklist_user_1000_no_module_2026-12-16.txt

Usage
  python scripts/audit_user_list_1000_modules.py
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

LIST = os.path.join(ROOT, "docs", "repo_queue_parts",
                    "user_list_1000_2026-12-16.txt")
OUT_MD = os.path.join(ROOT, "docs", "USER_LIST_1000_MODULE_AUDIT_2026-12-16.md")
OUT_LIST = os.path.join(ROOT, "docs", "repo_queue_parts",
                        "worklist_user_1000_no_module_2026-12-16.txt")


def read_list(path):
    out, seen = [], set()
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            s = line.strip()
            if not s or s.startswith("#") or "/" not in s:
                continue
            if s.lower() in seen:
                continue
            seen.add(s.lower())
            out.append(s)
    return out


def main():
    requested = read_list(LIST)

    from brain import programme_canon as pc
    from brain.empire_repos import slug_of

    canon = pc.canonical_set()
    try:
        from brain.empire_repos import tools as _tools_fn
        registry = _tools_fn()
    except Exception as exc:  # noqa: BLE001
        print("WARN tools() failed: %s" % exc)
        registry = {}

    rows = []
    for slug in requested:
        key = slug.lower()
        ident = slug_of({"slug": slug})
        mod_name = "brain.empire_%s_integration" % ident
        in_canon = key in canon
        path = os.path.join(ROOT, "brain", ("empire_%s_integration.py" % ident))
        file_ok = os.path.isfile(path)
        importable = False
        contract = False
        err = ""
        if file_ok:
            try:
                mod = importlib.import_module(mod_name)
                importable = True
                need = ["is_%s_available" % ident, "%s_get_info" % ident,
                        "%s_memory_add" % ident, "%s_memory_search" % ident,
                        "%s_run" % ident]
                contract = all(hasattr(mod, n) for n in need)
            except Exception as exc:  # noqa: BLE001
                err = "%s: %s" % (type(exc).__name__, exc)
        # brain.empire_repos.tools() keys are namespaced `empire_<ident>`
        in_tools = ("empire_" + ident) in registry
        rows.append({"slug": slug, "ident": ident, "in_canon": in_canon,
                     "file": file_ok, "importable": importable,
                     "contract": contract, "in_tools": in_tools, "error": err})

    def n(pred):
        return sum(1 for r in rows if pred(r))

    total = len(rows)
    full = n(lambda r: r["in_canon"] and r["file"] and r["importable"]
             and r["contract"] and r["in_tools"])
    no_module = [r["slug"] for r in rows if not (r["file"] and r["importable"])]

    lines = []
    A = lines.append
    A("# USER LIST 1000 — REAL INTEGRATION (MODULE) AUDIT")
    A("")
    A("Generated: %s by `scripts/audit_user_list_1000_modules.py`" %
      time.strftime("%Y-%m-%d %H:%M:%S%z"))
    A("")
    A("Requested: **%d**" % total)
    A("")
    A("| Check | pass | fail |")
    A("|---|---|---|")
    A("| slug in canonical programme | %d | %d |" %
      (n(lambda r: r["in_canon"]), total - n(lambda r: r["in_canon"])))
    A("| module file exists | %d | %d |" %
      (n(lambda r: r["file"]), total - n(lambda r: r["file"])))
    A("| module imports clean | %d | %d |" %
      (n(lambda r: r["importable"]), total - n(lambda r: r["importable"])))
    A("| 5-function contract present | %d | %d |" %
      (n(lambda r: r["contract"]), total - n(lambda r: r["contract"])))
    A("| entry in tools() registry | %d | %d |" %
      (n(lambda r: r["in_tools"]), total - n(lambda r: r["in_tools"])))
    A("")
    A("**Fully integrated (all five checks): %d/%d = %.1f%%**" %
      (full, total, full * 100.0 / total if total else 0))
    A("")
    A("## Summary of gaps")
    A("")
    A("- module missing/unimportable: **%d**" % len(no_module))
    A("- not in canonical programme: **%d**" %
      n(lambda r: not r["in_canon"]))
    A("")
    A("## Import errors (module exists but does not import)")
    A("")
    broken = [r for r in rows if r["file"] and not r["importable"]]
    if not broken:
        A("_none_")
    else:
        A("| slug | error |")
        A("|---|---|")
        for r in broken:
            A("| `%s` | `%s` |" % (r["slug"], r["error"][:120]))
    A("")
    A("## Worklist: repos with no working native module (%d)" % len(no_module))
    A("")
    for slug in no_module:
        A("- `%s`" % slug)

    with open(OUT_MD, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")

    with open(OUT_LIST, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("# 1000-list: no working native module (%d) — 2026-12-16\n"
                 % len(no_module))
        for slug in no_module:
            fh.write(slug + "\n")

    print("requested=%d full=%d (%.1f%%) no_module=%d not_in_canon=%d tools=%d"
          % (total, full, full * 100.0 / total if total else 0, len(no_module),
             n(lambda r: not r["in_canon"]), len(registry)))
    print("report -> %s" % OUT_MD)
    print("worklist -> %s" % OUT_LIST)
    return 0


if __name__ == "__main__":
    sys.exit(main())
