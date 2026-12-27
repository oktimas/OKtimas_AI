#!/usr/bin/env python3
"""Archive the 650d clones to the MEGA drive (the ~15 GB cloud volumes).

The local disks cannot hold the 121 GB source set, and the cloud *drive letters*
(G:…Z:) come and go when CloudStore X restarts.  So this script talks to the
`mega:` remote through the bundled `rclone.exe` directly — no drive letter
needed — and uploads one `tar.gz` per repo, smallest first, resumable:

    mega:OKTIMAS_BACKUP/650d_clones/<owner>__<repo>.tar.gz

State lives in `repo_sync/state/archive_650d.json`; a repo already recorded as
`uploaded` is skipped, so the job can be killed and restarted any time.

    python scripts/archive_clones_650d.py --dry-run
    python scripts/archive_clones_650d.py --phase metadata
    python scripts/archive_clones_650d.py --phase source --limit 20
    python scripts/archive_clones_650d.py --verify
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tarfile
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650d as ub  # noqa: E402

RCLONE = Path(r"C:\Users\Ibm\AppData\Local\Programs\CloudStoreX\tools\rclone\rclone.exe")
CLOUD_CFG = r"C:\Users\Ibm\AppData\Local\CloudStoreX\rclone.conf"
CLOUD_CPX = r"C:\Users\Ibm\AppData\Local\Programs\CloudStoreX\cpx.exe"
REMOTE = "mega:OKTIMAS_BACKUP/650d_clones"
# The 15 GB CloudStore volumes are Google-Drive rclone remotes (gdrive3 = Y:,
# gdrive4 = Z:, gdrive5 = W:, gdrive7 = U:, gdrive8 = T:, gdrive9 = S:).
# We talk to them directly through rclone (encrypted config + cpx password
# command) so the job does not depend on the Windows drive letters staying
# mounted.  MEGA stays as overflow.
TARGETS = ["gdrive3:OKTIMAS_650D_CLONES", "gdrive5:OKTIMAS_650D_CLONES",
           "gdrive4:OKTIMAS_650D_CLONES", "gdrive8:OKTIMAS_650D_CLONES",
           "gdrive7:OKTIMAS_650D_CLONES", "gdrive9:OKTIMAS_650D_CLONES",
           "mega:OKTIMAS_BACKUP/650d_clones"]
STATE = ROOT / "repo_sync" / "state" / "archive_650d.json"
TMP = Path(os.environ.get("TEMP", r"C:\Windows\Temp")) / "okt_archive_650d"
LEDGER = ROOT / "repo_sync" / "state" / "clone_650d.json"


def _is_local_target(target: str) -> bool:
    """True for a mounted local path like T:/... (not gdrive:/mega:)."""
    return not target.startswith(("mega:", "gdrive"))


def _is_gdrive(target: str) -> bool:
    return target.split(":", 1)[0].startswith("gdrive")


def _rclone(target: str) -> list[str]:
    """rclone command prefix for a target (adds the encrypted cloud config)."""
    base = [str(RCLONE)]
    if _is_gdrive(target):
        base += ["--config", CLOUD_CFG, "--password-command",
                 CLOUD_CPX + " secret emit-config-pass"]
    return base


# drive letter (old mount-based entries) -> rclone remote of the same 15 GB volume
MOUNT_REMOTE = {"Y:": "gdrive3", "Z:": "gdrive4", "W:": "gdrive5", "T:": "gdrive8",
                "U:": "gdrive7", "S:": "gdrive9", "O:": "gdrive2", "G:": "gdrive"}


def _same_volume(target: str, entry_target: str) -> bool:
    """True if two target strings live on the same 15 GB remote volume."""
    def remote_of(t: str) -> str:
        if t.startswith("gdrive"):
            return t.split(":", 1)[0]
        return MOUNT_REMOTE.get(t[:2], "")
    return remote_of(target) != "" and remote_of(target) == remote_of(entry_target)


def _target_used_gb(target: str, state: dict | None) -> float:
    seen: set = set()
    total = 0
    for rec in ((state or {}).get("repos") or {}).values():
        if rec.get("status") != "uploaded":
            continue
        t = str(rec.get("target") or "")
        if not (t == target or _same_volume(target, t)):
            continue
        name = rec.get("archive")
        if name in seen:
            continue
        seen.add(name)
        total += int(rec.get("bytes") or 0)
    return total / 1024**3


def _free_gb(target: str, state: dict | None = None) -> float:
    """Free space estimate: local letters are measured, cloud remotes = 14 - used."""
    if target.startswith("mega:"):
        return 12.0 - _target_used_gb(target, state)
    if _is_gdrive(target):
        return 14.0 - _target_used_gb(target, state)
    try:
        return shutil.disk_usage(target.split(":")[0] + ":/").free / 1024**3
    except Exception:
        return 0.0


def _pick_target(need_bytes: int, targets: list[str], state: dict | None = None) -> str:
    """First target in priority order that has room (15 GB drives first)."""
    for t in targets:
        if _free_gb(t, state) >= need_bytes / 1024**3 + 0.2:
            return t
    return ""


def _run(cmd: list[str], timeout: int = 1800) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, (p.stderr or p.stdout or "")[-300:]
    except subprocess.TimeoutExpired:
        return 124, "timeout"
    except Exception as exc:  # noqa: BLE001
        return 1, str(exc)[:200]


def _tar(src: Path, out: Path) -> int:
    """tar.gz one clone dir; returns bytes written (0 on failure)."""
    try:
        with tarfile.open(out, "w:gz", compresslevel=3) as tf:
            tf.add(str(src), arcname=src.name)
        return out.stat().st_size
    except Exception:
        return 0


def _tar_many(items: list[tuple[str, Path]], out: Path) -> int:
    """tar.gz several clone dirs into one archive; returns bytes written.

    Python's `TarFile.add` aborts on the first unreadable entry, and some upstream
    trees contain Windows-invalid names / >260-char paths.  So this walks the
    tree itself (extended-length prefix `\\\\?\\`) and adds entry by entry, skipping
    only what really cannot be read and recording how many were skipped.
    """
    skipped: list[str] = []
    try:
        with tarfile.open(out, "w:gz", compresslevel=3) as tf:
            for _slug, src in items:
                if not src.is_dir():
                    skipped.append(f"{_slug}: dir missing")
                    continue
                root = "\\\\?\\" + str(src.resolve())
                top = src.name
                try:
                    tf.add(root, arcname=top, recursive=False)
                except Exception as exc:  # noqa: BLE001
                    skipped.append(f"{top}: {exc}")
                for dirpath, dirnames, filenames in os.walk(root, onerror=lambda e: skipped.append(str(e)[:120])):
                    rel_dir = os.path.relpath(dirpath, root)
                    arc_dir = top if rel_dir == "." else top + "/" + rel_dir.replace("\\", "/")
                    for name in list(dirnames) + list(filenames):
                        full = os.path.join(dirpath, name)
                        arc = arc_dir + "/" + name
                        try:
                            tf.add(full, arcname=arc, recursive=False)
                        except Exception as exc:  # noqa: BLE001
                            skipped.append(f"{arc}: {type(exc).__name__}: {str(exc)[:80]}")
        if skipped:
            print(f"  tar note ({out.name}): skipped {len(skipped)} unreadable entries",
                  file=sys.stderr, flush=True)
        # TeraBox FUSE (T:) can be slow to expose a freshly closed file; poll
        # before calling it a failure, and fall back to the parent listing.
        last_err = None
        for _try in range(30):
            try:
                return out.stat().st_size
            except OSError as exc:
                last_err = exc
                try:
                    if out.name in os.listdir(out.parent):
                        return -1  # exists, size not stat-able yet — count as written
                except OSError:
                    pass
                time.sleep(2)
        print(f"  tar stat error ({out.name}): {last_err}", file=sys.stderr, flush=True)
        return 0
    except Exception as exc:  # noqa: BLE001
        print(f"  tar error ({out.name}): {type(exc).__name__}: {exc}",
              file=sys.stderr, flush=True)
        return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=("metadata", "source", "all"), default="all")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--batch-size", type=int, default=20,
                    help="how many repos go into one tar.gz (fewer requests = faster)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--targets", default="",
                    help="comma separated upload targets, e.g. O:/OKTIMAS_650D_CLONES,mega:OKTIMAS_BACKUP/650d_clones")
    ap.add_argument("--rehost-mega", action="store_true",
                    help="re-upload repos that were archived to MEGA before the 15GB drives were mounted")
    ap.add_argument("--state-file", default="",
                    help="override the ledger path (used by parallel shards)")
    ap.add_argument("--shard", default="",
                    help="K/N — process only every Nth todo item (1-based K)")
    args = ap.parse_args()
    global TARGETS
    if args.targets:
        TARGETS = [t.strip() for t in args.targets.split(",") if t.strip()]
    state_path = Path(args.state_file) if args.state_file else STATE
    shard_k, shard_n, shard_tag = 0, 1, ""
    if args.shard:
        k_s, _, n_s = args.shard.partition("/")
        shard_k, shard_n = int(k_s) - 1, max(1, int(n_s))
        shard_tag = "s%d_" % (shard_k + 1)

    ledger = json.loads(LEDGER.read_text(encoding="utf-8")).get("repos") or {}
    state = {"generated_at": "", "remote": REMOTE, "repos": {}}
    if state_path.exists():
        try:
            state = json.loads(state_path.read_text(encoding="utf-8"))
            state.setdefault("repos", {})
        except Exception:
            pass
    TMP.mkdir(parents=True, exist_ok=True)

    if args.verify:
        ok = bad = 0
        for slug, rec in sorted(state["repos"].items()):
            if rec.get("status") != "uploaded":
                continue
            target = rec.get("target") or REMOTE
            rc, _ = _run(_rclone(target) + ["lsf", f"{target}/{rec['archive']}",
                                            "--timeout", "30s"], 180)
            if rc == 0:
                ok += 1
            else:
                bad += 1
                print("  MISSING", slug, f"{target}/{rec['archive']}")
        print(f"verify: {ok} present, {bad} missing")
        return 0 if bad == 0 else 1

    todo = []
    for slug, rec in sorted(ledger.items()):
        phase = rec.get("phase", "")
        if args.phase != "all" and phase != args.phase:
            continue
        if not rec.get("dir") or not Path(rec["dir"]).is_dir():
            continue
        prev = state["repos"].get(slug) or {}
        if args.rehost_mega:
            # re-upload anything that is only on MEGA (or had no drive target)
            target = str(prev.get("target") or "")
            if prev.get("status") == "uploaded" and target and not target.startswith("mega:"):
                continue
        elif prev.get("status") == "uploaded":
            continue
        todo.append((slug, rec))
    todo.sort(key=lambda kv: int(kv[1].get("size_kb") or 0))
    if shard_n > 1:
        todo = [kv for i, kv in enumerate(todo) if i % shard_n == shard_k]
    if args.limit:
        todo = todo[: args.limit]
    print(f"to archive: {len(todo)} | remote {REMOTE} | rclone {RCLONE.exists()}")
    if args.dry_run:
        for slug, rec in todo[:10]:
            print("  +", slug, rec.get("phase"), f"{int(rec.get('size_kb') or 0)/1024:.1f} MB")
        print("dry-run: nothing archived")
        return 0

    uploaded = failed = 0
    batch_size = max(1, int(args.batch_size or 20))
    batches = [todo[i:i + batch_size] for i in range(0, len(todo), batch_size)]
    for bi, batch in enumerate(batches, 1):
        prefix = "rehost_" if args.rehost_mega else "batch_"
        name = "%s%s%s%s_%03d.tar.gz" % (prefix, time.strftime("%Y%m%d_%H%M%S"), args.phase,
                                         shard_tag, bi)
        items = [(slug, Path(rec["dir"])) for slug, rec in batch]
        # local target (T: 1TB drive): stream the tarball straight onto the target
        local_target = next((t for t in TARGETS if _is_local_target(t) and _free_gb(t, state) > 2.0), "")
        if local_target:
            try:
                Path(local_target).mkdir(parents=True, exist_ok=True)
            except Exception as exc:  # noqa: BLE001
                print(f"  target mkdir failed {local_target}: {exc}", file=sys.stderr)
                local_target = ""
        if local_target:
            archive = Path(local_target) / name
            size = _tar_many(items, archive)
            rc, err = (0, "") if size else (1, "tar failed")
            if size == 0:
                try:
                    archive.unlink(missing_ok=True)
                except Exception:
                    pass
            target = local_target
        else:
            archive = TMP / name
            archive.parent.mkdir(parents=True, exist_ok=True)
            size = _tar_many(items, archive)
            if not size:
                for slug, rec in batch:
                    state["repos"][slug] = {"status": "tar-failed", "phase": rec.get("phase")}
                failed += 1
                continue
            target = _pick_target(size, TARGETS, state)
            if not target:
                archive.unlink(missing_ok=True)
                for slug, rec in batch:
                    state["repos"][slug] = {"status": "no-target-space",
                                            "phase": rec.get("phase"), "bytes": size}
                failed += len(batch)
                print(f"  batch {bi}: no target with space for {size/1024/1024:.0f} MB")
                continue
            rc, err = _run(_rclone(target) + ["copyto", str(archive), f"{target}/{name}",
                                              "--timeout", "1800s", "--contimeout", "30s"], 7200)
            archive.unlink(missing_ok=True)
        status = "uploaded" if rc == 0 else "upload-failed"
        for slug, rec in batch:
            entry = {"status": status, "phase": rec.get("phase"), "archive": name,
                     "target": target, "batch": bi, "bytes": size,
                     "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
            if rc != 0:
                entry["error"] = err
            state["repos"][slug] = entry
        if rc == 0:
            uploaded += len(batch)
        else:
            failed += len(batch)
        state["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        state_path.write_text(json.dumps(state, indent=1), encoding="utf-8")
        print(f"  batch {bi}/{len(batches)} {len(batch)} repos"
              f" {'uploaded' if rc == 0 else 'FAILED'} {size/1024/1024:.1f} MB -> {target}")

    state["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    state_path.write_text(json.dumps(state, indent=1), encoding="utf-8")
    total = sum(int(r.get("bytes") or 0) for r in state["repos"].values()
                if r.get("status") == "uploaded")
    print(f"uploaded {uploaded} repos | failed {failed} | remote bytes {total/1024/1024:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
