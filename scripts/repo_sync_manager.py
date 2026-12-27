#!/usr/bin/env python3
"""OKTIMAS Repo Sync Manager.

Wave-based, resumable GitHub repo sync for the OKTIMAS empire.

What it does, per target line in a wave file:
  1. de-duplicate against what OKTIMAS already contains (integrations/, repos/,
     external/, external_clones/, vendor/, root *_integration.py, skills/)
  2. shallow-clone (``--depth 1 --single-branch --no-tags``) into the sync root
  3. fall back to a blob-less partial clone when a repo is too heavy
  4. capture license + size + HEAD commit metadata for the attribution ledger
  5. persist everything into a JSON state file so runs are resumable

Never destructive: it only creates directories under the sync root and writes
state/report files inside ``repo_sync/``.

Usage:
    python scripts/repo_sync_manager.py --census-only
    python scripts/repo_sync_manager.py --wave repo_sync/targets/wave01.txt
    python scripts/repo_sync_manager.py --wave ... --limit 5 --dry-run
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parent.parent
SYNC_DIR = WORKSPACE / "repo_sync"
STATE_FILE = SYNC_DIR / "state" / "repo_sync_state.json"
REPORT_FILE = SYNC_DIR / "REPORT.md"
LEDGER_FILE = SYNC_DIR / "LICENSE_LEDGER.md"

DEFAULT_DEST = Path(r"D:\OKTIMAS_REPOS")

FREE_SPACE_FLOOR_BYTES = 1_500_000_000  # keep 1.5 GB head-room on the sync drive


def gb(n: float) -> str:
    return f"{n / 1_000_000_000:.2f} GB"


# ---------------------------------------------------------------- existing index
def normalize(name: str) -> str:
    name = name.lower()
    name = name.replace("empire_", "")
    name = name.replace("_integration", "")
    name = name.replace("-", "").replace("_", "").replace(".", "")
    return name


DISK_INVENTORY = SYNC_DIR / "state" / "disk_inventory.json"


def load_disk_inventory() -> dict:
    """Prior large-scale clone set on the sync drive (from repo_sync_inventory.py)."""
    if DISK_INVENTORY.exists():
        try:
            return json.loads(DISK_INVENTORY.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            pass
    return {}


def build_existing_index() -> dict[str, str]:
    """Map normalized name -> where it already lives inside OKTIMAS."""
    index: dict[str, str] = {}
    inv = load_disk_inventory()
    for slug, meta in (inv.get("by_slug") or {}).items():
        repo = slug.split("/")[-1]
        index.setdefault(normalize(repo), f"disk:{meta.get('dir')}")
        index.setdefault(normalize(slug.replace("/", "")), f"disk:{meta.get('dir')}")
    dirs = ["integrations", "repos", "external", "external_clones", "vendor", "_vendor", "skills"]
    for d in dirs:
        p = WORKSPACE / d
        if not p.is_dir():
            continue
        for child in p.iterdir():
            if child.is_dir():
                index.setdefault(normalize(child.name), f"{d}/{child.name}")
                # 'owner__repo' style clones
                if "__" in child.name:
                    owner, _, repo = child.name.partition("__")
                    index.setdefault(normalize(repo), f"{d}/{child.name}")
    for f in WORKSPACE.glob("*_integration.py"):
        stem = f.stem
        key = normalize(stem)
        index.setdefault(key, f.name)
        # strip vendor prefix heuristics: empire_xxx_xxx_integration
        parts = stem.replace("empire_", "").replace("_integration", "").split("_")
        if parts:
            index.setdefault(normalize(parts[0]), f.name)
    return index


def find_existing(repo: str, index: dict[str, str]) -> str | None:
    key = normalize(repo)
    if key in index:
        return index[key]
    # token containment fallback (>=4 chars to avoid noise)
    if len(key) >= 4:
        for k, v in index.items():
            if len(k) >= 4 and (k == key or k.startswith(key) or key.startswith(k)):
                return v
    return None


# ------------------------------------------------------------------- git helpers
def run(cmd: list[str], cwd: Path | None = None, timeout: int | None = None) -> tuple[int, str]:
    try:
        proc = subprocess.run(
            cmd, cwd=str(cwd) if cwd else None, capture_output=True, text=True,
            timeout=timeout, encoding="utf-8", errors="replace",
        )
        return proc.returncode, (proc.stdout or "") + (proc.stderr or "")
    except subprocess.TimeoutExpired:
        return 124, "timeout"
    except FileNotFoundError as exc:
        return 127, str(exc)


def dir_size(path: Path) -> int:
    total = 0
    for root, _dirs, files in os.walk(path):
        for name in files:
            try:
                total += os.path.getsize(os.path.join(root, name))
            except OSError:
                pass
    return total


LICENSE_NAMES = re.compile(r"^(licen[cs]e|copying|copyright|notice|unlicense)(\.|$)", re.I)


def detect_license(repo_dir: Path) -> tuple[str, str]:
    """Return (license_file_name, first meaningful line)."""
    try:
        entries = sorted(repo_dir.iterdir(), key=lambda p: p.name)
    except OSError:
        return "", ""
    for entry in entries:
        if entry.is_file() and LICENSE_NAMES.match(entry.name):
            try:
                head = entry.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            first = ""
            for line in head.splitlines():
                line = line.strip()
                if line and not line.lower().startswith(("copyright", "all rights")):
                    first = line[:160]
                    break
            return entry.name, first
    return "", ""


def free_bytes(path: Path) -> int:
    try:
        return shutil.disk_usage(str(path)).free
    except OSError:
        return 0


# ------------------------------------------------------------------------ cloning
def clone_repo(url: str, dest: Path, name: str, mode: str = "auto",
               timeout: int = 1800) -> tuple[bool, str, str]:
    """Clone with progressive fallbacks. Returns (ok, strategy, message)."""
    attempts = [
        ("shallow", ["git", "clone", "--depth", "1", "--single-branch", "--no-tags", url, name]),
        ("partial-blobless", ["git", "clone", "--depth", "1", "--single-branch", "--no-tags",
                              "--filter=blob:none", url, name]),
        ("metadata-only", ["git", "clone", "--depth", "1", "--single-branch", "--no-tags",
                           "--filter=blob:none", "--sparse", "--no-checkout", url, name]),
        # smallest possible: commit graph only, no trees, no blobs, no checkout.
        # Gives a real git repo + remote + HEAD commit for a few hundred KB.
        ("treeless", ["git", "clone", "--depth", "1", "--single-branch", "--no-tags",
                      "--filter=tree:0", "--no-checkout", url, name]),
    ]
    if mode == "metadata":
        attempts = [attempts[2], attempts[1]]
    elif mode == "shallow":
        attempts = [attempts[0]]
    elif mode == "treeless":
        attempts = [attempts[3]]
    # Under heavy contention a stalled transfer never returns; make git itself
    # abort when throughput collapses instead of hanging for the whole timeout.
    slow_guard = ["-c", "http.lowSpeedLimit=1000", "-c", "http.lowSpeedTime=20"]
    attempts = [(what, cmd[:2] + slow_guard + cmd[2:]) for what, cmd in attempts]
    messages = []
    for strategy, cmd in attempts:
        if dest.exists():
            shutil.rmtree(dest, ignore_errors=True)
        code, out = run(cmd, cwd=dest.parent, timeout=timeout)
        if code == 0 and (dest / ".git").exists():
            return True, strategy, (messages + [out.strip()[-400:]])[-1]
        messages.append(f"[{strategy}] exit={code} {out.strip()[-300:]}")
    return False, "failed", " | ".join(messages)[-900:]


def load_state() -> dict:
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            pass
    return {"updated": None, "repos": {}}


def save_state(state: dict) -> None:
    state["updated"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")


def parse_wave(path: Path) -> list[dict]:
    rows = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 3:
            continue
        num, slug, url = parts[0], parts[1], parts[2]
        note = parts[3] if len(parts) > 3 else ""
        owner, _, repo = slug.partition("/")
        rows.append({"n": num, "slug": slug, "owner": owner, "repo": repo, "url": url, "note": note})
    return rows


# ------------------------------------------------------------------------ reports
def write_reports(state: dict, wave_name: str) -> None:
    repos = state.get("repos", {})
    cloned = {k: v for k, v in repos.items() if v.get("status") == "cloned"}
    skipped = {k: v for k, v in repos.items() if v.get("status") == "already_present"}
    blocked = {k: v for k, v in repos.items() if v.get("status") in {"space_blocked", "failed"}}
    total_bytes = sum(int(v.get("size_bytes") or 0) for v in cloned.values())

    lines = [
        "# OKTIMAS — Repo Sync Report",
        "",
        f"- Updated: `{state.get('updated')}`",
        f"- Sync root: `{state.get('dest')}`",
        f"- Last wave: `{wave_name}`",
        f"- Cloned: **{len(cloned)}** | Already present (skipped): **{len(skipped)}** | Blocked/failed: **{len(blocked)}**",
        f"- Disk used by clones: **{gb(total_bytes)}**",
        "",
        "## Cloned",
        "",
    ]
    if cloned:
        lines += ["| # | repo | strategy | size | license |", "|---|---|---|---|---|"]
        for key, v in sorted(cloned.items(), key=lambda kv: kv[1].get("n", "")):
            lines.append(
                f"| {v.get('n','')} | `{v.get('slug')}` | {v.get('strategy','')} | "
                f"{gb(int(v.get('size_bytes') or 0))} | {v.get('license_file','') or '-'} |"
            )
    else:
        lines.append("_none yet_")
    lines += ["", "## Skipped — already inside OKTIMAS", ""]
    if skipped:
        lines += [f"- `{v.get('slug')}` → `{v.get('existing_at')}`" for v in skipped.values()]
    else:
        lines.append("_none_")
    lines += ["", "## Blocked / failed", ""]
    if blocked:
        lines += [f"- `{v.get('slug')}` — {v.get('status')}: {str(v.get('message',''))[:200]}" for v in blocked.values()]
    else:
        lines.append("_none_")
    REPORT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")

    led = [
        "# License Ledger — cloned upstream repos",
        "",
        "Har repo ka original license us ke clone ke andar waisa hi rakha gaya hai.",
        "OKTIMAS code in repos ko vendor karke apna nahi banata; attribution neeche",
        "hai. Integration modules sirf adapter ke tor par kaam karte hain.",
        "",
        "| repo | url | HEAD | license file | license first line |",
        "|---|---|---|---|---|",
    ]
    for v in sorted(cloned.values(), key=lambda x: x.get("n", "")):
        led.append(
            f"| `{v.get('slug')}` | {v.get('url')} | `{str(v.get('head',''))[:12]}` | "
            f"{v.get('license_file','') or '-'} | {str(v.get('license_first','')).replace('|','/')[:80] or '-'} |"
        )
    LEDGER_FILE.write_text("\n".join(led) + "\n", encoding="utf-8")


# --------------------------------------------------------------------------- main
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="OKTIMAS wave-based repo sync")
    ap.add_argument("--wave", help="target wave file")
    ap.add_argument("--dest", default=str(DEFAULT_DEST), help="sync root (default D:\\OKTIMAS_REPOS)")
    ap.add_argument("--limit", type=int, default=0, help="max repos this run")
    ap.add_argument("--census-only", action="store_true", help="only dedupe, do not clone")
    ap.add_argument("--dry-run", action="store_true", help="show plan, change nothing")
    ap.add_argument("--force-clone", action="store_true",
                    help="ignore workspace integration index (clone even if a module exists)")
    ap.add_argument("--strategy", choices=("auto", "shallow", "metadata", "treeless"), default="auto",
                    help="auto=full fallbacks, shallow=full only, metadata=git metadata, "
                         "treeless=commit graph only (smallest)")
    ap.add_argument("--floor-gb", type=float, default=1.5, help="stop cloning below this free space")
    ap.add_argument("--timeout", type=int, default=1800,
                    help="seconds per clone attempt (use ~180 under heavy network contention)")
    args = ap.parse_args(argv)

    dest_root = Path(args.dest)
    index = build_existing_index()
    print(f"[census] existing OKTIMAS entries indexed: {len(index)}")

    if not args.wave:
        print("[census] no --wave given; index only")
        return 0

    wave_path = Path(args.wave)
    if not wave_path.is_absolute():
        wave_path = WORKSPACE / wave_path
    rows = parse_wave(wave_path)
    print(f"[census] wave '{wave_path.name}' -> {len(rows)} targets")

    state = load_state()
    state["dest"] = str(dest_root)
    repos = state.setdefault("repos", {})

    planned = []
    for row in rows:
        key = row["slug"]
        entry = repos.setdefault(key, {})
        entry.update({"n": row["n"], "slug": row["slug"], "url": row["url"], "note": row["note"]})
        existing = None if args.force_clone else find_existing(row["repo"], index)
        if existing:
            entry.update({"status": "already_present", "existing_at": existing})
            continue
        target = dest_root / f"{row['owner']}__{row['repo']}"
        if entry.get("status") == "cloned" and entry.get("path"):
            continue  # already cloned in an earlier root (D:, F:, ...)
        if target.exists() and (target / ".git").exists():
            entry.update({"status": "cloned", "path": str(target)})
            continue
        planned.append((row, target))

    print(f"[census] to clone: {len(planned)} | already in OKTIMAS: {len(rows) - len(planned)}")
    if args.census_only or args.dry_run:
        for row, target in planned:
            print(f"  PLAN {row['n']:>3} {row['slug']} -> {target}")
        if not args.dry_run:
            save_state(state)
            write_reports(state, wave_path.name)
        return 0

    if not dest_root.exists():
        dest_root.mkdir(parents=True, exist_ok=True)

    done = 0
    for row, target in planned:
        if args.limit and done >= args.limit:
            print("[sync] limit reached, stopping cleanly (resumable)")
            break
        free = free_bytes(dest_root)
        floor = {"metadata": 200_000_000, "treeless": 100_000_000}.get(
            args.strategy, int(args.floor_gb * 1_000_000_000))
        if free < floor:
            entry = repos[row["slug"]]
            entry.update({"status": "space_blocked",
                          "message": f"free space {gb(free)} below floor"})
            print(f"[space] {row['slug']} skipped — only {gb(free)} free")
            continue
        print(f"[sync] {row['n']:>3} {row['slug']} ... free={gb(free)}")
        t0 = time.time()
        ok, strategy, msg = clone_repo(row["url"], target, target.name, args.strategy,
                                       timeout=args.timeout)
        entry = repos[row["slug"]]
        if ok:
            lic_file, lic_first = detect_license(target)
            code, head = run(["git", "rev-parse", "HEAD"], cwd=target)
            size = dir_size(target)
            entry.update({
                "status": "cloned", "path": str(target), "strategy": strategy,
                "head": head.strip() if code == 0 else "",
                "size_bytes": size, "license_file": lic_file, "license_first": lic_first,
                "cloned_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "seconds": round(time.time() - t0, 1), "message": "",
            })
            print(f"        OK {strategy} {gb(size)} {entry['license_file'] or 'no-license-file'} "
                  f"({entry['seconds']}s)")
        else:
            entry.update({"status": "failed", "message": msg, "path": str(target)})
            print(f"        FAIL {msg[:200]}")
        done += 1
        save_state(state)
        write_reports(state, wave_path.name)

    save_state(state)
    write_reports(state, wave_path.name)
    cloned = sum(1 for v in repos.values() if v.get("status") == "cloned")
    print(f"[sync] done. state={STATE_FILE} cloned_total={cloned}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
