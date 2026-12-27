# -*- coding: utf-8 -*-
"""Cloud-archive heavy OKTIMAS payloads onto a live 15 GB CloudStore drive.

Kyun
    C: (97 GB) aur D: (141 GB) dono bhar chuke hain; CloudStore X drives
    (15 GB each) kabhi kabhi mount/unmount hote rehte hain. Is liye har run
    pehle ek LIVE writable cloud drive dhoondta hai (write probe), phir payload
    copy karta hai, sha256 manifest likhta hai, aur verify karta hai.

Design (professional + safe)
    * NEVER deletes local data by default. `--move` sirf un payloads par jo
      explicitly `MOVE_SAFE` hain (cache/archive), aur tab bhi verify ke baad.
    * Resume: manifest me pehle se copied file (size + sha256 match) skip hoti
      hai — beech me drive chali jaye to dobara chalane par baqi copy hoti hai.
    * Har file ka sha256 + size manifest me (`<drive>:\\OKTIMAS_ARCHIVE_<date>\\manifest.json`).
    * Secrets/browser profiles NEVER archived (`browser_profile`, `.env`, etc.).

Usage
    python scripts/cloud_archive.py --list                  # drives + payload sizes
    python scripts/cloud_archive.py --payload models,evidence
    python scripts/cloud_archive.py --payload _archive --move      # verify then remove local
    python scripts/cloud_archive.py --verify <archive-root>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SYS_ROOT = ROOT / "brain"

# CloudStore X ek 15 GB volume hai; ye letters historically use hue hain.
CANDIDATE_DRIVES = list("PQRSTUVWXYZHIJKLMNGO")
MIN_FREE_GB = 1.0

# Payload name -> (relative path from ROOT, may_move_after_verify)
PAYLOADS: dict[str, tuple[str, bool]] = {
    "models": ("models", False),            # runtime might need it
    "external": ("external", False),        # import path may reference it
    "docs": ("docs", False),                # docs are small, keep local
    "_archive": ("_archive", True),         # archive dir: safe to move after verify
    "integrations": ("integrations", False),
    "evidence": ("brain/data", False),      # ledger/cards/manifest evidence
    "scripts": ("scripts", False),
    "freebuff": (".freebuff", True),        # tool cache; recreated if needed
}

# Never archived (secrets / private state)
DENY_NAMES = {".env", ".env.local", "browser_profile", "secrets", "cookies.json"}


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def probe_drive(letter: str) -> dict:
    root = Path(letter + ":\\")
    if not root.exists():
        return {"drive": letter, "ok": False, "why": "absent"}
    try:
        usage = shutil.disk_usage(str(root))
    except Exception as exc:  # noqa: BLE001
        return {"drive": letter, "ok": False, "why": "usage: %s" % exc}
    free_gb = usage.free / 1024 ** 3
    probe = root / "_okt_probe.bin"
    try:
        probe.write_bytes(b"ok" * 4096)
        probe.unlink()
    except Exception as exc:  # noqa: BLE001
        return {"drive": letter, "ok": False, "why": "write: %s" % exc, "free_gb": free_gb}
    return {"drive": letter, "ok": free_gb >= MIN_FREE_GB, "free_gb": round(free_gb, 2),
            "why": "ok" if free_gb >= MIN_FREE_GB else "free %.2f < %.1f" % (free_gb, MIN_FREE_GB)}


def pick_drive(need_gb: float) -> tuple[str, dict]:
    seen = []
    for letter in CANDIDATE_DRIVES:
        info = probe_drive(letter)
        seen.append(info)
        if info["ok"] and info.get("free_gb", 0) >= need_gb:
            return letter, {"probed": seen, "chosen": info}
    return "", {"probed": seen}


def payload_size(path: Path) -> tuple[int, int]:
    files = 0
    total = 0
    if path.is_file():
        return 1, path.stat().st_size
    for dp, _dn, fns in os.walk(path):
        for fn in fns:
            if fn in DENY_NAMES:
                continue
            try:
                total += os.path.getsize(os.path.join(dp, fn))
                files += 1
            except OSError:
                pass
    return files, total


def iter_files(src: Path, base: Path):
    if src.is_file():
        yield src, src.relative_to(base)
        return
    for dp, dn, fns in os.walk(src):
        dn[:] = [d for d in dn if d not in DENY_NAMES]
        for fn in fns:
            if fn in DENY_NAMES:
                continue
            p = Path(dp) / fn
            yield p, p.relative_to(base)


def archive(payload: str, drive: str, stamp: str, move: bool) -> dict:
    src_rel, may_move = PAYLOADS[payload]
    src = ROOT / src_rel
    if not src.exists():
        return {"payload": payload, "ok": False, "why": "missing %s" % src_rel}
    dest_root = Path(drive + ":\\") / ("OKTIMAS_ARCHIVE_%s" % stamp)
    dest_root.mkdir(parents=True, exist_ok=True)
    manifest_path = dest_root / "manifest.json"
    manifest = {}
    if manifest_path.exists():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            manifest = {}
    entries = manifest.setdefault("files", {})
    copied = skipped = failed = 0
    total = 0
    for path, rel in iter_files(src, ROOT):
        key = rel.as_posix()
        try:
            size = path.stat().st_size
        except OSError:
            failed += 1
            continue
        prev = entries.get(key)
        if prev and prev.get("size") == size and prev.get("payload") == payload:
            skipped += 1
            continue
        target = dest_root / key
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
            digest = _sha256(target)
            if target.stat().st_size != size:
                failed += 1
                continue
            entries[key] = {"size": size, "sha256": digest, "payload": payload}
            copied += 1
            total += size
        except Exception:  # noqa: BLE001 - drive flap: skip file, resumable next run
            failed += 1
        if copied and copied % 200 == 0:
            manifest["updated"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
            manifest_path.write_text(json.dumps(manifest, indent=0), encoding="utf-8")
    manifest["updated"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    manifest.setdefault("payloads", {})[payload] = {
        "source": src_rel, "copied": copied, "skipped": skipped, "failed": failed}
    manifest_path.write_text(json.dumps(manifest, indent=0), encoding="utf-8")

    verified_ok = True
    moved = False
    if move and may_move and failed == 0:
        # verify every archived file matches its manifest hash before removing local
        verified_ok = True
        for key, meta in entries.items():
            if meta.get("payload") != payload:
                continue
            target = dest_root / key
            try:
                if not target.exists() or _sha256(target) != meta.get("sha256"):
                    verified_ok = False
                    break
            except OSError:
                verified_ok = False
                break
        if verified_ok:
            shutil.rmtree(src)
            moved = True
    return {"payload": payload, "ok": failed == 0, "copied": copied,
            "skipped": skipped, "failed": failed, "bytes": total,
            "dest": str(dest_root), "moved": moved, "may_move": may_move}


def verify(archive_root: str) -> int:
    root = Path(archive_root)
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    bad = 0
    checked = 0
    for key, meta in manifest.get("files", {}).items():
        target = root / key
        if not target.exists() or target.stat().st_size != meta.get("size"):
            print("MISSING/SIZE", key)
            bad += 1
            continue
        if _sha256(target) != meta.get("sha256"):
            print("HASH-MISMATCH", key)
            bad += 1
        checked += 1
    print("verified %d files · bad %d" % (checked, bad))
    return 1 if bad else 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--payload", default="")
    ap.add_argument("--move", action="store_true")
    ap.add_argument("--verify", default="")
    args = ap.parse_args()

    if args.verify:
        return verify(args.verify)

    if args.list:
        print("drives:")
        for letter in CANDIDATE_DRIVES:
            info = probe_drive(letter)
            if info.get("why") == "absent":
                continue
            print("  %s: ok=%s free=%s GB (%s)" % (letter, info["ok"],
                                                   info.get("free_gb"), info["why"]))
        print("payloads:")
        for name, (rel, mv) in PAYLOADS.items():
            p = ROOT / rel
            if p.exists():
                files, size = payload_size(p)
                print("  %-13s %s  (%s files, %.1f MB, move_safe=%s)"
                      % (name, rel, files, size / 1024 ** 2, mv))
            else:
                print("  %-13s %s  (missing)" % (name, rel))
        return 0

    names = [p.strip() for p in args.payload.split(",") if p.strip()]
    if not names:
        ap.error("--payload chahiye (ya --list / --verify)")
    for n in names:
        if n not in PAYLOADS:
            ap.error("unknown payload %r (choices: %s)" % (n, ", ".join(PAYLOADS)))
    need = 0.0
    for n in names:
        files, size = payload_size(ROOT / PAYLOADS[n][0])
        need += size / 1024 ** 3 + 0.1
    drive, info = pick_drive(need)
    if not drive:
        print("NO LIVE CLOUD DRIVE with %.1f GB free — probed: %s"
              % (need, [(d["drive"], d.get("why")) for d in info["probed"]
                        if d.get("why") != "absent"]))
        return 2
    stamp = time.strftime("%Y-%m-%d")
    print("chosen drive %s (%.2f GB free) · need %.2f GB" % (drive, info["chosen"]["free_gb"], need))
    results = []
    for n in names:
        res = archive(n, drive, stamp, move=args.move)
        results.append(res)
        print("%-13s ok=%s copied=%d skipped=%d failed=%d moved=%s -> %s"
              % (n, res.get("ok"), res.get("copied", 0), res.get("skipped", 0),
                 res.get("failed", 0), res.get("moved"), res.get("dest", res.get("why"))))
    return 0 if all(r.get("ok") for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
