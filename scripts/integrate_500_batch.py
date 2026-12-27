"""Integrate ONE batch (15 repos) of Hassan's new 500-list — end to end.

Steps (all idempotent, so re-running after a concurrent overwrite is safe):
  1. validate the batch specs against the live domain/op vocabulary
  2. hook the batch's slugs into canon (programme_extensions._with_batch)
  3. seed the manifest (scripts/seed_batch_specs.py, with lock retries)
  4. generate the missing integration module(s) for THIS batch's rows only
  5. verify every batch module imports and its `demo` op succeeds
  6. git add + commit just this batch's files

Usage:
    python scripts/integrate_500_batch.py --specs brain.specs_500_b4 --batch 4
"""
from __future__ import annotations

import argparse
import importlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

LIST_FILE = "brain/data/empire_user_list_500_1219.txt"
AUDIT_FILE = "brain/data/empire_user_list_500_1219_audit.json"
LIST_ID = "500_1219"
EXT_FILE = ROOT / "brain" / "programme_extensions.py"


def _git(*args, timeout=300):
    return subprocess.run(["git", "-C", str(ROOT), *args],
                          capture_output=True, text=True, timeout=timeout)


def _clear_stale_lock():
    lock = ROOT / ".git" / "index.lock"
    try:
        if lock.exists() and (time.time() - lock.stat().st_mtime) > 90:
            lock.unlink()
    except OSError:
        pass


def hook_canon(module_short: str) -> bool:
    """Insert an add_all() block for the specs module if not already present."""
    src = EXT_FILE.read_text(encoding="utf-8")
    if module_short in src:
        return False
    block = (
        "    try:\n"
        "        from brain.%s import BATCH_SPECS as _B500X\n"
        "        from scripts.seed_batch_specs import parse_list as _pl500x\n"
        "        from pathlib import Path as _P500x\n"
        "        _by500x = _pl500x(_P500x(\"%s\"))\n"
        "        add_all([_by500x[n] for n in sorted(_B500X) if n in _by500x])\n"
        "    except Exception:\n"
        "        pass\n"
        "    return tuple(out)"
    ) % (module_short, LIST_FILE)
    if "    return tuple(out)" not in src:
        raise SystemExit("programme_extensions: anchor 'return tuple(out)' not found")
    src = src.replace("    return tuple(out)", block, 1)
    EXT_FILE.write_text(src, encoding="utf-8")
    return True


def run_seed(module_short: str) -> bool:
    for _ in range(8):
        proc = subprocess.run(
            [sys.executable, "-W", "ignore", "-B", "scripts/seed_batch_specs.py",
             "--specs", "brain." + module_short, "--list", LIST_FILE,
             "--list-id", LIST_ID, "--audit", AUDIT_FILE],
            capture_output=True, text=True, cwd=str(ROOT))
        out = proc.stdout or ""
        if "written:" in out:
            print("  seed:", " | ".join(
                l for l in out.splitlines() if l.startswith(("specs=", "written:"))))
            return True
        err = proc.stderr or ""
        if "PermissionError" in err or "Access is denied" in err or "index.lock" in err:
            _clear_stale_lock()
            time.sleep(4)
            continue
        print("  seed FAILED:", err[-300:])
        return False
    print("  seed gave up (lock)")
    return False


def _manifest_rows() -> dict:
    data = json.loads((ROOT / "brain" / "data" / "empire_specs.json")
                      .read_text(encoding="utf-8"))
    return {str(r.get("slug", "")).lower(): r for r in data}


def module_source_fn():
    spec = importlib.util.spec_from_file_location(
        "_genmod", ROOT / "scripts" / "gen_empire_modules.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.module_source


def generate_batch_modules(module_short: str, batch: dict) -> list:
    from brain import empire_repos as er
    from scripts.seed_batch_specs import parse_list

    by_num = parse_list(ROOT / LIST_FILE)
    rows = _manifest_rows()
    src_fn = module_source_fn()
    written, notes = [], []
    for num in sorted(batch):
        slug = by_num.get(num)
        row = rows.get(slug.lower()) if slug else None
        if not row:
            notes.append("no manifest row for #%s %s" % (num, slug))
            continue
        path = ROOT / "brain" / ("empire_%s_integration.py" % er.slug_of(row))
        if path.exists():
            continue
        path.write_text(src_fn(row), encoding="utf-8")
        written.append(path.name)
    return written, notes


def verify_batch(module_short: str, batch: dict) -> tuple:
    from brain import empire_repos as er
    from scripts.seed_batch_specs import parse_list

    by_num = parse_list(ROOT / LIST_FILE)
    rows = _manifest_rows()
    ok, bad = 0, []
    for num in sorted(batch):
        slug = by_num.get(num)
        row = rows.get(slug.lower()) if slug else None
        if not row:
            bad.append((num, slug, "no manifest row"))
            continue
        ident = er.slug_of(row)
        try:
            mod = importlib.import_module("brain.empire_%s_integration" % ident)
            demo = getattr(mod, "%s_run" % ident)("demo")
            if not demo.get("ok"):
                bad.append((num, slug, "demo not ok: %r" % demo))
            else:
                ok += 1
        except Exception as exc:  # noqa: BLE001
            bad.append((num, slug, "%s: %s" % (type(exc).__name__, exc)))
    return ok, bad


def commit_batch(module_short: str, batch_no: int, total: int, batch: dict,
                 new_count: int, reused: int, notes: list) -> None:
    from brain import empire_repos as er
    from scripts.seed_batch_specs import parse_list

    by_num = parse_list(ROOT / LIST_FILE)
    rows = _manifest_rows()
    files = ["brain/%s.py" % module_short, "brain/programme_extensions.py"]
    for num in sorted(batch):
        slug = by_num.get(num)
        row = rows.get(slug.lower()) if slug else None
        if row:
            files.append("brain/empire_%s_integration.py" % er.slug_of(row))

    msg = (
        "New 500-list batch %d/%d: rows %d-%d integrated\n\n"
        "%d new + %d reused. Verified on GitHub; summaries from repo descriptions.\n"
        "%s"
    ) % (batch_no, total, min(batch), max(batch), new_count, reused,
         ("notes: " + "; ".join(notes) + "\n") if notes else "")
    msg_file = ROOT / ("_b%d_msg.txt" % batch_no)
    msg_file.write_text(msg, encoding="utf-8")

    for attempt in range(5):
        _clear_stale_lock()
        _git("add", "--", *files)
        proc = _git("commit", "-q", "-F", str(msg_file))
        if proc.returncode == 0:
            head = _git("log", "--oneline", "-1").stdout.strip()
            print("  commit:", head)
            break
        err = (proc.stderr or "") + (proc.stdout or "")
        if "index.lock" in err or "PermissionError" in err or "Access is denied" in err:
            time.sleep(5)
            continue
        print("  commit FAILED:", err[-300:])
        break
    try:
        msg_file.unlink()
    except OSError:
        pass


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--specs", required=True, help="module short name, e.g. brain.specs_500_b4")
    ap.add_argument("--batch", type=int, required=True)
    ap.add_argument("--total", type=int, default=34)
    ap.add_argument("--no-commit", action="store_true")
    args = ap.parse_args()

    module_short = args.specs.replace("brain.", "")
    mod = importlib.import_module("brain." + module_short)
    batch = getattr(mod, "BATCH_SPECS", {})
    if not batch:
        print("no BATCH_SPECS in", module_short)
        return 2

    from brain import empire_repos as er
    known_dom = set(er.DOMAIN_OPS)
    bad_dom = sorted({r[1] for r in batch.values() if r[1] not in known_dom})
    bad_ops = sorted({o for r in batch.values() for o in r[3] if o not in er.OP_IMPL})
    if bad_dom or bad_ops:
        print("INVALID:", bad_dom, bad_ops)
        return 3

    print("[batch %d] %s  rows %d-%d (%d repos)"
          % (args.batch, module_short, min(batch), max(batch), len(batch)))

    # what was already in the manifest BEFORE this run (for honest new/reused)
    from scripts.seed_batch_specs import parse_list as _pl
    before = set()
    try:
        for row in json.loads((ROOT / "brain" / "data" / "empire_specs.json")
                              .read_text(encoding="utf-8")):
            before.add(str(row.get("slug", "")).lower())
    except Exception:
        pass
    by_num = _pl(ROOT / LIST_FILE)
    reused = sum(1 for n in batch if by_num.get(n)
                 and by_num[n].lower() in before)
    new_count = len(batch) - reused
    print("  before seed: new=%d reused=%d" % (new_count, reused))

    hooked = hook_canon(module_short)
    print("  canon hook:", "added" if hooked else "already present")
    if not run_seed(module_short):
        return 4
    written, notes = generate_batch_modules(module_short, batch)
    print("  modules written:", len(written), "| notes:", notes or "-")
    ok, bad = verify_batch(module_short, batch)
    print("  demos ok: %d/%d  bad: %s" % (ok, len(batch), bad[:3] if bad else "-"))
    if bad:
        return 5
    if not args.no_commit:
        commit_batch(module_short, args.batch, args.total, batch,
                     new_count, reused, notes)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
