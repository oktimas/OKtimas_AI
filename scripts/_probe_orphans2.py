# -*- coding: utf-8 -*-
"""Probe 2: which lesson rows belong to the zero-row orphan domains?"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

WANT = {"array-storage", "c2-framework", "proptech", "browser-automation"}
MODULES = ["lesson_905_specs", "lesson_948_specs", "lesson_sec1000_specs",
           "lesson_168_specs", "empire_domains_lesson_905",
           "empire_domains_lesson_948", "empire_domains_lesson_sec1000",
           "empire_domains_lesson_168", "domains_920"]


def main() -> int:
    # 1) What do the lesson spec tables say for these domains?
    for mod in MODULES:
        import importlib
        try:
            m = importlib.import_module("brain." + mod)
        except Exception as exc:  # noqa: BLE001
            print("module %s: %s" % (mod, exc))
            continue
        specs = getattr(m, "SPECS", None)
        if isinstance(specs, dict):
            hits = {num: spec for num, spec in specs.items()
                    if isinstance(spec, (list, tuple)) and spec
                    and str(spec[0]) in WANT}
            print("\n%s: SPECS %d rows; orphan-domain rows=%d" % (
                mod, len(specs), len(hits)))
            for num, spec in list(hits.items())[:12]:
                print("   #%s %s -> %s" % (num, spec, ""))

    # 2) user list files for rows mentioning the domains
    from brain import user_batch_905, user_batch_948, user_batch_sec1000
    for modname, mod in (("user_batch_905", user_batch_905),
                         ("user_batch_948", user_batch_948),
                         ("user_batch_sec1000", user_batch_sec1000)):
        try:
            rows = mod.repo_rows()
        except Exception as exc:  # noqa: BLE001
            print(modname, "repo_rows err", exc)
            continue
        print("\n%s repo_rows=%d sample=%s" % (modname, len(rows), rows[:1]))

    # 3) Tests expectations
    for name in ("test_empire_batch_168.py", "test_empire_semantics_905.py",
                 "test_empire_semantics.py", "test_empire_batch_905.py"):
        p = ROOT / "tests" / name
        if not p.is_file():
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        for pat in ("browser_plan", "browser_budget", "grpo", "array_plan",
                    "chunk_check", "extra_ops"):
            for m in re.finditer(pat, text):
                line = text.count("\n", 0, m.start()) + 1
                seg = text.splitlines()[line - 1].strip()
                print("  %s:%d %s" % (name, line, seg[:150]))
                break
    return 0


if __name__ == "__main__":
    sys.exit(main())
