# -*- coding: utf-8 -*-
"""Quarantine the dead-code audit's safe candidates — reversible, manifest-backed.

Input : brain/data/dead_code_2026-12-18.json  (written by dead_code_audit.py)
Move  : <module path>  ->  _quarantine/dead_modules_2026-12-18/<same rel path>
Proof : brain/data/quarantine_2026-12-18.json  (sha256 + original path + reason)
Undo  : scripts/restore_quarantined_2026-12-18.py (generated next to the manifest)

Rules (hard-coded, not configurable):
  * sirf woh modules jo audit ne "quarantine candidate" kaha (tracked + unchanged
    + unreferenced) — dynamic `safe_import` bridges kabhi nahi
  * __init__.py, tool_registry.py, empire_repos.py, programme_canon.py,
    main.py, config.py — kabhi move nahi
  * workspace ke bahar kuch nahi
  * name me "test" ho to skip
  * kuch bhi move hone se pehle dry-run output dikhta hai

    python scripts/quarantine_dead_modules.py --dry-run
    python scripts/quarantine_dead_modules.py
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT_JSON = ROOT / "brain" / "data" / "dead_code_2026-12-18.json"
STAMP = "2026-12-18"
STORE = ROOT / "_quarantine" / ("dead_modules_" + STAMP)
MANIFEST = ROOT / "brain" / "data" / ("quarantine_%s.json" % STAMP)
RESTORE = ROOT / "scripts" / ("restore_quarantined_%s.py" % STAMP)

PROTECTED = {"__init__.py", "tool_registry.py", "empire_repos.py",
             "programme_canon.py", "main.py", "config.py", "safe_import.py",
             "empire_impl_lesson_164.py", "empire_domains_lesson_164.py"}

RESTORE_TMPL = '''# -*- coding: utf-8 -*-
"""Undo `scripts/quarantine_dead_modules.py` for {stamp} (generated).

    python scripts/restore_quarantined_{stamp}.py            # restore everything
    python scripts/restore_quarantined_{stamp}.py --dry-run
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "brain" / "data" / "quarantine_{stamp}.json"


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
    moved, skipped = [], []
    for module in candidates:
        rel = str(module).replace(".", "/")
        if rel.endswith("/"):
            rel += "__init__"
        path = ROOT / (rel + ".py")
        if not path.is_file():
            skipped.append({"module": module, "reason": "file not found"})
            continue
        if path.name in PROTECTED or "test" in path.name.lower():
            skipped.append({"module": module, "reason": "protected name"})
            continue
        if not str(path.resolve()).startswith(str(ROOT.resolve())):
            skipped.append({"module": module, "reason": "outside workspace"})
            continue
        target = STORE / path.relative_to(ROOT)
        moved.append({"module": module,
                      "original_path": str(path.relative_to(ROOT)),
                      "quarantine_path": str(target.relative_to(ROOT)),
                      "sha256": sha256(path), "bytes": path.stat().st_size})
    total_mb = sum(m["bytes"] for m in moved) / 1048576.0
    print("candidates=%d · to move=%d · skipped=%d · size=%.2f MB"
          % (len(candidates), len(moved), len(skipped), total_mb))
    for row in moved[:15]:
        print("  %-58s -> %s" % (row["original_path"], row["quarantine_path"]))
    if len(moved) > 15:
        print("  ... %d more" % (len(moved) - 15))
    if args.dry_run:
        print("dry run — kuch move nahi hua")
        return 0

    payload = {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "audit": str(AUDIT_JSON.relative_to(ROOT)),
               "moved": [], "skipped": skipped}
    # Merge with an existing manifest so a re-run never erases the record of
    # modules quarantined by an earlier run (2026-12-21 fix: a second run
    # overwrote the 79-entry manifest with a 1-entry one).
    if MANIFEST.is_file():
        try:
            old = json.loads(MANIFEST.read_text(encoding="utf-8"))
            payload["moved"] = list(old.get("moved") or [])
        except Exception:
            pass
    STORE.mkdir(parents=True, exist_ok=True)
    for row in moved:
        src = ROOT / row["original_path"]
        dst = ROOT / row["quarantine_path"]
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dst))
        payload["moved"] = [m for m in payload["moved"]
                            if m.get("original_path") != row["original_path"]]
        payload["moved"].append(row)
    MANIFEST.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
    RESTORE.write_text(RESTORE_TMPL.format(stamp=STAMP), encoding="utf-8")
    print("moved %d modules · manifest %s · restore %s"
          % (len(payload["moved"]), MANIFEST.relative_to(ROOT), RESTORE.relative_to(ROOT)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
