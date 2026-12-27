# -*- coding: utf-8 -*-
"""Quarantine the 2026-12-20 dead-code candidates — reversible, manifest-backed.

Input : brain/data/dead_code_2026-12-20.json   (fresh audit, 8 candidates)
Move  : <module path> -> _quarantine/dead_modules_2026-12-20/<same rel path>
Proof : brain/data/quarantine_2026-12-20.json  (sha256 + original path + reason)
Undo  : scripts/restore_quarantined_2026-12-20.py (generated)

Why these 8 are safe to move (evidence from scripts/triage_quarantine_fast.py):
  * 7 brain/*_integration.py optional-package stubs are superseded by newer
    modules for the same repo (ag2_i/ag2ai, benchmarks_i, gemini_cli_i2,
    hive_i/aden_hive, pentest_swarm_ai_i, runtime_i/runtime_j, and the empire
    graph-of-thoughts module); zero references, zero registry entries, no tests;
  * tools/backtesting_tool.py: unreferenced; its 8 sibling quant tools were
    already quarantined on 2026-12-18, and its only mention was a now-stale
    lazy export in tools/__init__.py which this script removes.

Hard rules (same as the 2026-12-18 script):
  * only modules the audit itself called quarantine candidates
  * never touch protected names (__init__.py, tool_registry.py, ...)
  * a dry-run prints the whole plan first
  * the stale tools/__init__.py export entries are removed with a backup and
    only after the file is verified to parse

    python scripts/quarantine_dead_modules_2026-12-20.py --dry-run
    python scripts/quarantine_dead_modules_2026-12-20.py
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT_JSON = ROOT / "brain" / "data" / "dead_code_2026-12-20.json"
STAMP = "2026-12-20"
STORE = ROOT / "_quarantine" / ("dead_modules_" + STAMP)
MANIFEST = ROOT / "brain" / "data" / ("quarantine_%s.json" % STAMP)
RESTORE = ROOT / "scripts" / ("restore_quarantined_%s.py" % STAMP)
TOOLS_INIT = ROOT / "tools" / "__init__.py"

PROTECTED = {"__init__.py", "tool_registry.py", "empire_repos.py",
             "programme_canon.py", "main.py", "config.py", "safe_import.py"}

RESTORE_TMPL = '''# -*- coding: utf-8 -*-
"""Undo quarantine_dead_modules_2026-12-20.py (generated).

    python scripts/restore_quarantined_2026-12-20.py            # restore all
    python scripts/restore_quarantined_2026-12-20.py --dry-run

Also prints the tools/__init__.py export line to re-add if needed.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "brain" / "data" / "quarantine_2026-12-20.json"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    restored = missing = 0
    for row in data["moved"]:
        src = ROOT / row["quarantine_path"]
        dst = ROOT / row["original_path"]
        if not src.is_file():
            missing += 1
            continue
        print("%s -> %s" % (row["quarantine_path"], row["original_path"]))
        if not args.dry_run:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dst))
        restored += 1
    for row in data.get("tools_init_removed", []):
        print("NOTE: re-add to tools/__init__.py _EXPORTS: %r: (%r, %r)"
              % (row["name"], row["module"], row["attr"]))
    print("restored %d, missing %d" % (restored, missing))
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    if not AUDIT_JSON.is_file():
        print("missing audit json:", AUDIT_JSON.relative_to(ROOT))
        return 2
    audit = json.loads(AUDIT_JSON.read_text(encoding="utf-8"))
    candidates = audit.get("quarantine_modules") or []

    # 1) plan the moves
    moved, skipped = [], []
    for module in candidates:
        rel = str(module).replace(".", "/")
        path = ROOT / (rel + ".py")
        if not path.is_file():
            skipped.append({"module": module, "reason": "file not found"})
            continue
        if path.name in PROTECTED:
            skipped.append({"module": module, "reason": "protected name"})
            continue
        # real test files only — a plain `"test" in name` rule wrongly matches
        # pentest_swarm_ai_integration.py and backtesting_tool.py
        if path.name.startswith("test_") or path.name.endswith("_test.py"):
            skipped.append({"module": module, "reason": "test file"})
            continue
        if not str(path.resolve()).startswith(str(ROOT.resolve())):
            skipped.append({"module": module, "reason": "outside workspace"})
            continue
        target = STORE / path.relative_to(ROOT)
        moved.append({"module": module,
                      "original_path": str(path.relative_to(ROOT)),
                      "quarantine_path": str(target.relative_to(ROOT)),
                      "sha256": sha256(path), "bytes": path.stat().st_size})

    # 2) plan the tools/__init__.py stale-export removal
    init_src = TOOLS_INIT.read_text(encoding="utf-8")
    moved_rels = {m["original_path"].replace("\\", "/") for m in moved}
    removed_exports = []
    new_init = init_src
    for name, mod, attr in re.findall(
            r'"([A-Za-z_][A-Za-z0-9_]*)":\s*\(\s*"(\.?[A-Za-z0-9_.]+)"\s*,\s*"([A-Za-z_][A-Za-z0-9_]*)"\s*\)',
            init_src):
        if not mod.startswith("."):
            continue
        target_rel = "tools/" + mod[1:].replace(".", "/") + ".py"
        if target_rel in moved_rels or not (ROOT / target_rel).is_file():
            line_re = re.compile(r'^\s*"%s":\s*\([^)]*\),\s*$' % re.escape(name), re.M)
            new_init = line_re.sub("", new_init)
            removed_exports.append({"name": name, "module": mod, "attr": attr,
                                    "target": target_rel,
                                    "reason": "module missing" if not (ROOT / target_rel).is_file()
                                              else "module being quarantined now"})

    total_kb = sum(m["bytes"] for m in moved) / 1024.0
    print("candidates=%d · to move=%d · skipped=%d · size=%.1f KB"
          % (len(candidates), len(moved), len(skipped), total_kb))
    for row in moved:
        print("  %-58s -> %s" % (row["original_path"], row["quarantine_path"]))
    print("stale tools/__init__.py exports to remove: %d" % len(removed_exports))
    for row in removed_exports:
        print("  %-22s (%s)" % (row["name"], row["reason"]))
    if skipped:
        print("skipped:", skipped)
    if args.dry_run:
        print("dry run — kuch move nahi hua")
        return 0

    # verify the new tools/__init__.py still parses before writing anything
    compile(new_init, str(TOOLS_INIT), "exec")

    payload = {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "audit": str(AUDIT_JSON.relative_to(ROOT)),
               "moved": [], "skipped": skipped,
               "tools_init_removed": removed_exports}

    STORE.mkdir(parents=True, exist_ok=True)
    for row in moved:
        src = ROOT / row["original_path"]
        dst = ROOT / row["quarantine_path"]
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dst))
        payload["moved"].append(row)

    if removed_exports:
        backup = TOOLS_INIT.with_suffix(".py.%s.bak" % STAMP)
        shutil.copy2(TOOLS_INIT, backup)
        TOOLS_INIT.write_text(new_init, encoding="utf-8")
        payload["tools_init_backup"] = str(backup.relative_to(ROOT))

    MANIFEST.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
    RESTORE.write_text(RESTORE_TMPL, encoding="utf-8")
    print("moved %d modules · manifest %s · restore %s"
          % (len(payload["moved"]), MANIFEST.relative_to(ROOT), RESTORE.relative_to(ROOT)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
