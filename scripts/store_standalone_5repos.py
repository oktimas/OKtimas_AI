# -*- coding: utf-8 -*-
"""Store the 5 standalone repos (2026-12-25) on the T: 1 TB drive — resumable.

Staging (local): repo_sync/standalone_2026_12_25/*.tar.gz + manifest.json
Destination   : T:/OKTIMAS_REPOS_STANDALONE/<file>
State ledger  : repo_sync/state/clone_standalone_5repos.json
Log           : docs/repo_queue_parts/clone_standalone_5repos_2026-12-25.log

T: is a TeraBox FUSE-rclone mount that occasionally vanishes; each file is
copied, then size + SHA-256 are verified on the T: side.  If T: is missing the
run stops cleanly and can be re-run later (resume).

Usage:
    python -X utf8 scripts/store_standalone_5repos.py
    python -X utf8 scripts/store_standalone_5repos.py --verify
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STAGING = ROOT / "repo_sync" / "standalone_2026_12_25"
STATE_FILE = ROOT / "repo_sync" / "state" / "clone_standalone_5repos.json"
LOG_FILE = ROOT / "docs" / "repo_queue_parts" / "clone_standalone_5repos_2026-12-25.log"
STORE = Path("T:/OKTIMAS_REPOS_STANDALONE")


def log(msg: str) -> None:
    line = "[%s] %s" % (datetime.now().strftime("%H:%M:%S"), msg)
    print(line, flush=True)
    try:
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(LOG_FILE, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except OSError:
        pass


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def save_state(state: dict) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = STATE_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=1, ensure_ascii=False), encoding="utf-8")
    tmp.replace(STATE_FILE)


def t_ready() -> bool:
    try:
        return STORE.parent.is_dir()
    except OSError:
        return False


def verify_row(row: dict) -> dict:
    target = STORE / row["file"]
    if not target.is_file():
        return {"ok": False, "error": "missing on T:"}
    size = target.stat().st_size
    if size != int(row["bytes"]):
        return {"ok": False, "error": "size mismatch %d != %d" % (size, row["bytes"])}
    digest = sha256_file(target)
    if digest != row["sha256"]:
        return {"ok": False, "error": "sha256 mismatch"}
    return {"ok": True, "bytes": size, "sha256": digest}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true", help="verify files already on T:")
    ap.add_argument("--force", action="store_true", help="recopy even if state says stored")
    args = ap.parse_args()

    manifest = load_json(STAGING / "manifest.json", {"repos": []})
    rows = manifest.get("repos") or []
    if not rows:
        log("staging manifest missing/empty: %s" % (STAGING / "manifest.json"))
        return 2

    if not t_ready():
        log("T: mount unavailable — stopping cleanly (staging kept in %s)" % STAGING)
        return 2

    state = load_json(STATE_FILE, {"repos": {}})
    state.setdefault("repos", {})
    state.setdefault("started", datetime.now().isoformat(timespec="seconds"))
    STORE.mkdir(parents=True, exist_ok=True)

    if args.verify:
        ok = 0
        bad = 0
        for row in rows:
            res = verify_row(row)
            log("verify %-52s %s" % (row["file"], "OK" if res["ok"] else res["error"]))
            ok += 1 if res["ok"] else 0
            bad += 0 if res["ok"] else 1
        log("verify done ok=%d bad=%d" % (ok, bad))
        return 0 if bad == 0 else 1

    stored = 0
    skipped = 0
    failed = 0
    for row in rows:
        slug = row["slug"]
        prev = state["repos"].get(slug) or {}
        target = STORE / row["file"]
        if (not args.force and prev.get("status") == "stored"
                and target.is_file() and target.stat().st_size == int(row["bytes"])):
            check = verify_row(row)
            if check["ok"]:
                skipped += 1
                log("[skip] %-52s already stored on T: (%d bytes)" % (row["file"], row["bytes"]))
                continue
        src = STAGING / row["file"]
        if not src.is_file():
            failed += 1
            state["repos"][slug] = {"status": "failed", "error": "staging file missing",
                                    "at": datetime.now().isoformat(timespec="seconds")}
            save_state(state)
            log("[fail] %-52s staging file missing" % row["file"])
            continue
        if not t_ready():
            log("T: mount gone mid-run — stopping cleanly (resumable)")
            save_state(state)
            return 2
        t0 = time.time()
        try:
            shutil.copyfile(src, target)
        except OSError as exc:
            failed += 1
            state["repos"][slug] = {"status": "failed", "error": str(exc),
                                    "at": datetime.now().isoformat(timespec="seconds")}
            save_state(state)
            log("[fail] %-52s write error: %s" % (row["file"], exc))
            if not t_ready():
                log("T: mount gone — stopping cleanly")
                return 2
            continue
        check = {"ok": False, "error": "not verified yet"}
        for _ in range(15):
            time.sleep(1)
            check = verify_row(row)
            if check["ok"]:
                break
        if check["ok"]:
            stored += 1
            state["repos"][slug] = {
                "status": "stored", "file": str(target), "bytes": check["bytes"],
                "sha256": check["sha256"], "license": row["license"],
                "seconds": round(time.time() - t0, 1),
                "at": datetime.now().isoformat(timespec="seconds"),
            }
            save_state(state)
            log("[ok  ] %-52s stored %8.2f MB %.1fs" % (
                row["file"], row["bytes"] / 1e6, time.time() - t0))
        else:
            failed += 1
            state["repos"][slug] = {"status": "failed", "error": check["error"],
                                    "at": datetime.now().isoformat(timespec="seconds")}
            save_state(state)
            log("[fail] %-52s %s" % (row["file"], check["error"]))

    # write manifest + SHA256SUMS on T: as well
    try:
        (STORE / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
        sums = "\n".join("%s  %s" % (r["sha256"], r["file"]) for r in rows) + "\n"
        (STORE / "SHA256SUMS.txt").write_text(sums, encoding="utf-8")
    except OSError as exc:
        log("manifest/sums write failed on T:: %s" % exc)

    state["updated"] = datetime.now().isoformat(timespec="seconds")
    save_state(state)
    done = sum(1 for v in state["repos"].values() if v.get("status") == "stored")
    log("run DONE stored=%d skipped=%d failed=%d total_stored=%d/%d" % (
        stored, skipped, failed, done, len(rows)))
    return 0 if (failed == 0 and done == len(rows)) else 1


if __name__ == "__main__":
    raise SystemExit(main())
