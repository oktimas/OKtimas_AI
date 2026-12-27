#!/usr/bin/env python3
"""Supervisor: keep the source-archive fetch alive until every row is resolved.

The 1 TB TeraBox drive (T:) detaches and reattaches every few minutes, so a
single run of `snapshot_wave_920.py` exits as soon as the drive is missing.
This supervisor runs the four waves in parallel threads and simply re-runs a
wave that stopped before every row had a final status

    present | snapshot | missing | skipped

It also re-syncs the E: archives to T: (`scripts/copy_archives.py`) when the
copy left failures behind.  Heartbeat and counts go to
`repo_sync/state/supervisor_fetch.json`; stdout goes to
`repo_sync/supervisor_fetch.out`.

    python scripts/supervise_fetch.py --drive T --max-hours 6
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable
WAVES = (
    ("w650f_a", "snap_650f_a_arch"),
    ("w650f_b", "snap_650f_b_arch"),
    ("w920_a", "snap_920_a_arch"),
    ("w920_b", "snap_920_b_arch"),
)
DONE = {"present", "snapshot", "missing", "skipped"}
HEARTBEAT = ROOT / "repo_sync" / "state" / "supervisor_fetch.json"
_stop = threading.Event()
_lock = threading.Lock()
_progress: dict = {}


def wave_slugs(wave: str) -> list[str]:
    path = ROOT / "repo_sync" / "targets" / f"{wave}.txt"
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            parts = line.split("|")
            if len(parts) >= 2:
                out.append(parts[1].strip())
    return out


def remaining(wave: str, state_name: str, drive: str = "T") -> list[str]:
    """Rows that still need work — state alone is not trusted.

    A flapping cloud drive can drop files that a previous run had written while
    the state file still says `present`/`snapshot`; so for those two statuses the
    archive is re-checked on disk and re-queued when it is gone.
    """
    p = ROOT / "repo_sync" / "state" / f"{state_name}.json"
    repos = {}
    if p.exists():
        try:
            repos = json.loads(p.read_text(encoding="utf-8")).get("repos", {})
        except Exception:  # noqa: BLE001
            repos = {}
    arch_dir = Path(f"{drive}:/OKTIMAS_REPOS/_archives")
    rem = []
    for slug in wave_slugs(wave):
        status = (repos.get(slug) or {}).get("status")
        if status in ("present", "snapshot"):
            owner, _, repo = slug.partition("/")
            if (arch_dir / f"{owner}__{repo}.tar.gz").exists() and \
                    (arch_dir / f"{owner}__{repo}.json").exists():
                continue
            rem.append(slug)
            continue
        if status in DONE:
            continue
        rem.append(slug)
    return rem


def heartbeat() -> None:
    with _lock:
        payload = {"updated": datetime.now().isoformat(timespec="seconds"),
                   "progress": dict(_progress)}
    tmp = HEARTBEAT.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(payload, indent=1), encoding="utf-8")
    tmp.replace(HEARTBEAT)


def run_wave(wave: str, state_name: str, args, out_path: Path, err_path: Path) -> None:
    attempt = 0
    while not _stop.is_set():
        rem = remaining(wave, state_name, args.drive)
        with _lock:
            _progress[wave] = {"remaining": len(rem), "attempt": attempt}
        if not rem:
            return
        attempt += 1
        cmd = [PY, "-u", "scripts/snapshot_wave_920.py",
               "--wave", f"repo_sync/targets/{wave}.txt",
               "--dest", f"{args.drive}:\\OKTIMAS_REPOS",
               "--archive", "--workers", str(args.workers),
               "--cap-mb", str(args.cap_mb), "--floor-gb", str(args.floor_gb),
               "--state", f"repo_sync/state/{state_name}.json",
               "--wait-drive", "240"]
        with open(out_path, "ab") as out, open(err_path, "ab") as err:
            out.write(f"\n=== attempt {attempt} ({len(rem)} remaining) ===\n".encode())
            out.flush()
            try:
                subprocess.run(cmd, cwd=str(ROOT), stdout=out, stderr=err, timeout=3600)
            except subprocess.TimeoutExpired:
                out.write(b"=== worker timeout ===\n")
                out.flush()
        time.sleep(args.pause)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--drive", default="T")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--cap-mb", type=int, default=100)
    ap.add_argument("--floor-gb", type=float, default=0.5)
    ap.add_argument("--pause", type=float, default=8.0)
    ap.add_argument("--max-hours", type=float, default=6.0)
    args = ap.parse_args()

    print(f"supervisor start: drive={args.drive} waves={len(WAVES)}", flush=True)
    threads = []
    for wave, state_name in WAVES:
        out_path = ROOT / "repo_sync" / f"{state_name}.out"
        err_path = ROOT / "repo_sync" / f"{state_name}.err"
        t = threading.Thread(target=run_wave, args=(wave, state_name, args, out_path, err_path),
                             daemon=True, name=wave)
        t.start()
        threads.append(t)

    t0 = time.time()
    while any(t.is_alive() for t in threads):
        heartbeat()
        if time.time() - t0 > args.max_hours * 3600:
            print("max hours reached; stopping", flush=True)
            _stop.set()
            break
        time.sleep(15)
    heartbeat()
    print("supervisor done", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
