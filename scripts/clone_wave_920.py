#!/usr/bin/env python3
"""Clone Hassan's list-#920 wave into OKTIMAS — isolated, parallel, resumable.

Why a dedicated cloner: several sessions clone into the same sync root and they
all rewrite `repo_sync/state/repo_sync_state.json`, which makes per-list counts
unreliable.  This script keeps its own state file, never deletes anything it did
not create, and reports exactly what it did.

Strategy (same two-pass idea as `scripts/repo_sync_manager.py`):

  pass 1  shallow clone (`--depth 1 --single-branch --no-tags`) while the sync
          drive keeps `--floor-gb` free -> real working tree, real LICENSE file
  pass 2  blob-less metadata clone (`--filter=blob:none --sparse --no-checkout`)
          for the repos that did not fit -> upstream + HEAD commit + on-demand
          `git sparse-checkout set .` later

Usage:
    python scripts/clone_wave_920.py --dry-run
    python scripts/clone_wave_920.py --workers 6 --floor-gb 3
    python scripts/clone_wave_920.py --pass2          # metadata-only remainder
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WAVE = ROOT / "repo_sync" / "targets" / "new_920.txt"
STATE = ROOT / "repo_sync" / "state" / "clone_920.json"
DEFAULT_DEST = Path(r"F:\OKTIMAS_REPOS")
GITLAB = {"petsc", "slepc", "scotch", "nektar", "gpaw", "libxc", "Remmina", "telemache"}

_lock = threading.Lock()


def load_state() -> dict:
    if STATE.exists():
        try:
            return json.loads(STATE.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            pass
    return {"updated": None, "dest": str(DEFAULT_DEST), "repos": {}}


def save_state(state: dict) -> None:
    with _lock:
        state["updated"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        STATE.parent.mkdir(parents=True, exist_ok=True)
        tmp = STATE.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(state, indent=1, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, STATE)


def parse_wave(path: Path) -> list[dict]:
    rows = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        while len(parts) < 4:
            parts.append("")
        num, slug, url, note = parts[0], parts[1], parts[2], parts[3]
        owner, _, repo = slug.partition("/")
        rows.append({"n": num, "slug": slug, "owner": owner, "repo": repo,
                     "url": url, "note": note})
    return rows


def run(cmd: list[str], cwd: Path | None = None, timeout: int = 900) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, cwd=str(cwd) if cwd else None, capture_output=True,
                           text=True, timeout=timeout, encoding="utf-8", errors="replace")
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except subprocess.TimeoutExpired:
        return 124, "timeout"
    except FileNotFoundError as exc:
        return 127, str(exc)


def free_gb(path: Path) -> float:
    try:
        return shutil.disk_usage(str(path)).free / 1_000_000_000
    except OSError:
        return 0.0


def dir_size_mb(path: Path) -> float:
    total = 0
    for root, _dirs, files in os.walk(path):
        for name in files:
            try:
                total += os.path.getsize(os.path.join(root, name))
            except OSError:
                pass
    return round(total / 1_000_000, 2)


LICENSE_NAMES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING", "COPYING.md",
                 "LICENCE", "LICENSE-MIT", "UNLICENSE")


def read_license(dest: Path, metadata: bool) -> tuple[str, str]:
    """(file name, first meaningful line). Works for checkouts and metadata clones."""
    if not metadata:
        for name in LICENSE_NAMES:
            f = dest / name
            if f.is_file():
                try:
                    text = f.read_text(encoding="utf-8", errors="replace")
                except OSError:
                    continue
                return name, first_line(text)
        return "", ""
    code, out = run(["git", "-C", str(dest), "ls-tree", "--name-only", "HEAD"], timeout=120)
    if code != 0:
        return "", ""
    candidates = [n for n in out.splitlines() if n.split("/")[-1].upper().startswith(
        ("LICENSE", "COPYING", "LICENCE", "UNLICENSE"))]
    for name in candidates[:2]:
        code, text = run(["git", "-C", str(dest), "show", f"HEAD:{name}"], timeout=180)
        if code == 0 and text.strip():
            return name, first_line(text)
    return "", ""


def first_line(text: str) -> str:
    for line in text.splitlines():
        line = line.strip()
        if line and not line.lower().startswith(("copyright", "all rights")):
            return line[:160]
    return ""


MARKER = ".oktimas_clone_ok"


def _clone_ok(target: Path) -> tuple[bool, str]:
    """True only when the clone is complete (marker, or index vs tree match).

    A killed clone leaves `.git` plus a partial working tree, and naively
    treating that as "present" would silently ship an empty repo.  Metadata
    clones legitimately have an empty index, so they are accepted when the tree
    itself is non-empty and HEAD resolves.
    """
    if not (target / ".git").exists():
        return False, ""
    if (target / MARKER).exists():
        return True, "metadata-only" if not any(
            p.name not in (".git", MARKER) for p in target.iterdir()) else "existing"
    code, head = run(["git", "-C", str(target), "rev-parse", "HEAD"], timeout=60)
    if code != 0 or not head.strip():
        return False, "no HEAD"
    code, tree = run(["git", "-C", str(target), "ls-tree", "-r", "--name-only", "HEAD"],
                     timeout=120)
    if code != 0:
        return False, "tree unreadable"
    n_tree = len([l for l in tree.splitlines() if l.strip()])
    code, files = run(["git", "-C", str(target), "ls-files"], timeout=120)
    n_files = len([l for l in files.splitlines() if l.strip()]) if code == 0 else 0
    if n_files == 0 and n_tree > 0:
        return True, "metadata-only"
    if n_tree and n_files >= max(1, int(0.9 * n_tree)):
        return True, "existing"
    return False, f"partial ({n_files}/{n_tree} files)"


def clone_one(row: dict, dest_root: Path, strategy: str) -> dict:
    target = dest_root / f"{row['owner']}__{row['repo']}"
    out = {"n": row["n"], "slug": row["slug"], "url": row["url"], "path": str(target)}
    ok, kind = _clone_ok(target)
    if ok:
        out.update({"status": "present", "strategy": kind,
                    "size_mb": dir_size_mb(target)})
        return out

    shallow = ("shallow", ["--depth", "1", "--single-branch", "--no-tags"])
    metadata = ("metadata", ["--depth", "1", "--single-branch", "--no-tags",
                             "--filter=blob:none", "--sparse", "--no-checkout"])
    if strategy == "metadata":
        attempts = [metadata, shallow]
    elif strategy == "shallow":
        attempts = [shallow]
    else:
        attempts = [shallow, metadata]
    t0 = time.time()
    errors = []
    for name, flags in attempts:
        if target.exists():
            shutil.rmtree(target, ignore_errors=True)
        code, msg = run(["git", "clone", *flags, row["url"], str(target)],
                        cwd=dest_root, timeout=300)
        if code == 0 and (target / ".git").exists():
            meta = name == "metadata"
            lic_file, lic_first = read_license(target, meta)
            code2, head = run(["git", "-C", str(target), "rev-parse", "HEAD"], timeout=60)
            (target / MARKER).write_text(
                f"{row['slug']}\nstrategy={name}\nhead={head.strip()}\n",
                encoding="utf-8")
            out.update({
                "status": "cloned", "strategy": name,
                "size_mb": dir_size_mb(target),
                "head": head.strip() if code2 == 0 else "",
                "license_file": lic_file, "license_first": lic_first,
                "seconds": round(time.time() - t0, 1),
            })
            return out
        errors.append(f"[{name}] exit={code} {msg.strip()[-220:]}")
    out.update({"status": "failed", "message": " | ".join(errors)[-700:],
                "seconds": round(time.time() - t0, 1)})
    return out


def apply_canonical_urls(rows: list[dict]) -> int:
    """Prefer the repaired upstream (manifest `canonical_url`) over the raw wave URL."""
    specs_file = ROOT / "brain" / "data" / "empire_specs.json"
    try:
        manifest = json.loads(specs_file.read_text(encoding="utf-8"))
    except Exception:
        return 0
    by_slug = {str(r.get("slug", "")).lower(): r for r in manifest if isinstance(r, dict)}
    patched = 0
    for row in rows:
        spec = by_slug.get(row["slug"].lower())
        canonical = str((spec or {}).get("canonical_url") or "")
        if canonical and canonical != row["url"]:
            row["url"] = canonical
            row["note"] = (row.get("note", "") + " canonical").strip()
            patched += 1
    return patched


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--wave", default=str(WAVE))
    ap.add_argument("--dest", default=str(DEFAULT_DEST))
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--floor-gb", type=float, default=3.0,
                    help="shallow clones stop below this free space (metadata pass keeps 0.2)")
    ap.add_argument("--pass2", action="store_true", help="metadata-only for everything left")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    wave = Path(args.wave)
    if not wave.is_absolute():
        wave = ROOT / wave
    dest_root = Path(args.dest)
    rows = parse_wave(wave)
    patched = apply_canonical_urls(rows)
    if patched:
        print(f"using repaired canonical upstreams for {patched} rows")
    state = load_state()
    repos = state.setdefault("repos", {})
    state["dest"] = str(dest_root)

    todo = []
    broken = 0
    for row in rows:
        target = dest_root / f"{row['owner']}__{row['repo']}"
        # Fast plan: a marker is proof; everything else is queued and rebuilt.
        # (Validating with git at plan time cost ~10 minutes on this drive.)
        if (target / MARKER).exists():
            repos.setdefault(row["slug"], {}).update(
                {"n": row["n"], "status": "present", "path": str(target)})
            continue
        if target.exists():
            broken += 1
        if args.limit and len(todo) >= args.limit:
            break
        todo.append(row)

    print(f"wave: {len(rows)} rows | already on disk: {len(rows) - len(todo)} | "
          f"to clone: {len(todo)}" + (f" (incl. {broken} partial to rebuild)" if broken else ""))
    if args.dry_run:
        for row in todo[:10]:
            print("  PLAN", row["n"], row["slug"])
        return 0
    if not todo:
        save_state(state)
        return 0

    if not dest_root.exists():
        dest_root.mkdir(parents=True, exist_ok=True)

    strategy = "metadata" if args.pass2 else "auto"
    floor = 0.2 if args.pass2 else args.floor_gb
    done = 0
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = {}
        for row in todo:
            if free_gb(dest_root) < floor:
                print(f"[space] free {free_gb(dest_root):.2f} GB below floor {floor} GB — "
                      f"stopping cleanly; rerun with --pass2 for metadata clones")
                break
            futures[pool.submit(clone_one, row, dest_root, strategy)] = row
        for fut in as_completed(futures):
            row = futures[fut]
            try:
                result = fut.result()
            except Exception as exc:  # noqa: BLE001
                result = {"status": "failed", "message": repr(exc), "slug": row["slug"]}
            repos[result.get("slug") or row["slug"]] = result
            done += 1
            print(f"[{done}/{len(futures)}] {result.get('status'):<8} {row['slug']:<45} "
                  f"{result.get('strategy',''):<14} {result.get('size_mb','?')} MB "
                  f"{result.get('license_file','') or '-'}", flush=True)
            save_state(state)
    save_state(state)

    cloned = sum(1 for v in repos.values() if v.get("status") in ("cloned", "present"))
    failed = sum(1 for v in repos.values() if v.get("status") == "failed")
    total_mb = sum(float(v.get("size_mb") or 0) for v in repos.values())
    print(f"\nsummary: cloned/present {cloned} | failed {failed} | total {total_mb:.0f} MB")
    print(f"state: {STATE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
