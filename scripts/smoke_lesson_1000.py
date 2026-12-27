# -*- coding: utf-8 -*-
"""End-to-end smoke: every repo of the 1000-list must really work.

Per repo this script asserts, without mocks:

  1. `brain/empire_<ident>_integration.py` imports
  2. the 5-function contract exists and `is_<id>_available()` is True
  3. `<id>_get_info()` matches the manifest (slug, domain, ops)
  4. the REGISTRY path works: `tools()["empire_<id>"]["func"]("demo")` is ok
  5. `run_op(spec, "demo")` is ok, and we count how many demos executed a real
     op (`example` present) vs only reported `needs_inputs`
  6. every domain op is *callable*: a no-argument call must either succeed or
     answer with an input-demand error — a crash or "op not implemented" fails
  7. memory round-trip on a sample of repos

Exit code 0 only when nothing failed.  Writes
  docs/USER_LIST_1000_SMOKE_2026-12-16.md

Usage: python scripts/smoke_lesson_1000.py
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import user_batch_1000 as ub  # noqa: E402

OUT = os.path.join(ROOT, "docs", "USER_LIST_1000_SMOKE_2026-12-16.md")

INPUT_DEMAND = ("required", "missing", "needs_inputs", "needs inputs",
                "bad arguments", "pass ", "provide ", "give ")


def _is_input_demand(res: dict) -> bool:
    """An op that answers `ok: False` WITH guidance is honest, not broken.

    The shared engines use three shapes for that:
      {"ok": False, "error": "<fn>() missing 1 required argument..."}
      {"ok": False, "note": "pass bbox=[west, south, east, north]"}
      {"ok": False, "warnings": ["name is required", "url is required"]}
    A real failure has none of them — empty guidance, or "op not implemented".
    """
    err = str(res.get("error") or "")
    note = str(res.get("note") or "")
    warns = " ".join(str(w) for w in (res.get("warnings") or []))
    if res.get("needs_inputs"):
        return True
    blob = (err + " " + note + " " + warns).strip()
    if "not implemented" in blob.lower():
        return False
    if not blob:
        return False
    low = blob.lower()
    return any(tok in low for tok in INPUT_DEMAND)


def main():
    from brain import empire_repos as er

    manifest = {}
    with open(os.path.join(ROOT, "brain", "data", "empire_specs.json"),
              encoding="utf-8") as fh:
        for row in json.load(fh):
            if isinstance(row, dict) and row.get("slug"):
                manifest[str(row["slug"]).lower()] = row

    registry = er.tools()
    fails = []
    input_demand = 0
    ops_probed = 0
    real_demo = 0
    registry_ok = 0
    checked = 0

    for row in ub.repo_rows():
        slug = row["slug"]
        spec = manifest.get(row["slug_lower"])
        if spec is None:
            fails.append((slug, "no manifest spec"))
            continue
        ident = er.slug_of(spec)
        mod_name = "brain.empire_%s_integration" % ident
        try:
            mod = importlib.import_module(mod_name)
        except Exception as exc:  # noqa: BLE001
            fails.append((slug, "import: %s: %s" % (type(exc).__name__, exc)))
            continue

        # 2 + 3: contract and info truth
        try:
            if not getattr(mod, "is_%s_available" % ident)():
                fails.append((slug, "is_available() False"))
                continue
            info = getattr(mod, "%s_get_info" % ident)()
        except Exception as exc:  # noqa: BLE001
            fails.append((slug, "contract: %s: %s" % (type(exc).__name__, exc)))
            continue
        if info.get("slug") != spec["slug"]:
            fails.append((slug, "info slug mismatch"))
            continue
        if info.get("domain") != spec["domain"]:
            fails.append((slug, "info domain mismatch"))
            continue
        if not info.get("ops"):
            fails.append((slug, "info ops empty"))
            continue
        checked += 1

        # 4: the agent-facing registry path
        entry = registry.get("empire_" + ident)
        if not entry:
            fails.append((slug, "missing from tools() registry"))
        else:
            try:
                out = entry["func"]("demo")
                if out.get("ok"):
                    registry_ok += 1
                else:
                    fails.append((slug, "registry demo: %s" % out.get("error")))
            except Exception as exc:  # noqa: BLE001
                fails.append((slug, "registry raised %s: %s"
                              % (type(exc).__name__, exc)))

        # 5: demo executed through run_op
        demo = er.run_op(spec, "demo")
        if not demo.get("ok"):
            fails.append((slug, "demo: %s" % demo.get("error")))
        elif "example" in demo and "needs_inputs" not in json.dumps(demo.get("example", {})):
            real_demo += 1

        # 6: every op callable; input-demand is honest, a crash is not
        for op in [o for o in er.ops_of(spec) if o != "demo"]:
            ops_probed += 1
            res = er.run_op(spec, op)
            if res.get("ok"):
                continue
            if _is_input_demand(res):
                input_demand += 1
                continue
            fails.append((slug, "%s: %s" % (
                op, res.get("error") or res.get("note") or "no guidance")))

    # 7: memory round-trip on a sample
    sample = ub.repo_rows()[::100]
    for row in sample:
        spec = manifest.get(row["slug_lower"])
        if not spec:
            continue
        ident = er.slug_of(spec)
        mod = importlib.import_module("brain.empire_%s_integration" % ident)
        try:
            added = getattr(mod, "%s_memory_add" % ident)("smoke artefact")
            hits = getattr(mod, "%s_memory_search" % ident)("smoke artefact", k=3)
            if not added or not isinstance(hits, list):
                fails.append((row["slug"], "memory round-trip failed"))
        except Exception as exc:  # noqa: BLE001
            fails.append((row["slug"], "memory: %s: %s" % (type(exc).__name__, exc)))

    total = len(ub.repo_rows())
    lines = []
    A = lines.append
    A("# USER LIST 1000 — END-TO-END SMOKE")
    A("")
    A("Run: %s by `scripts/smoke_lesson_1000.py`" %
      time.strftime("%Y-%m-%d %H:%M:%S%z"))
    A("")
    A("| metric | value |")
    A("|---|---|")
    A("| repos in list | %d |" % total)
    A("| module + contract + info truth OK | %d |" % checked)
    A("| registry `tools()[\"empire_<id>\"][\"func\"]` ok | %d |" % registry_ok)
    A("| demo executed a REAL op | %d |" % real_demo)
    A("| domain ops probed | %d |" % ops_probed)
    A("| honest input-demand answers | %d |" % input_demand)
    A("| failures | %d |" % len(fails))
    A("")
    if fails:
        A("## Failures")
        A("")
        A("| repo | problem |")
        A("|---|---|")
        for slug, why in fails[:200]:
            A("| `%s` | %s |" % (slug, why))
    else:
        A("**No failures.** Every repo of the list imports, answers its contract,")
        A("is reachable through the tool registry and runs its ops.")

    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")

    print("total=%d checked=%d registry_ok=%d real_demo=%d ops=%d input_demand=%d fails=%d"
          % (total, checked, registry_ok, real_demo, ops_probed,
             input_demand, len(fails)))
    print("report -> %s" % OUT)
    for slug, why in fails[:25]:
        print("  FAIL %-48s %s" % (slug, why))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
