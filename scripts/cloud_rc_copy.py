"""Copy C: OKTIMAS data to the CloudStoreX Google Drive remote via rclone rc API.

Uses the already-running rclone mount (no rclone.conf access needed: it is
encrypted). Each item: sync/copy local -> remote, wait, verify stats, then
only if verified replace the local folder with a junction to the G: drive.
"""
from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

LOG = Path(r"C:\Users\Ibm\OneDrive\Desktop\OKTIMAS_AI\docs\move_c_oktimas_cloud_rc_2026-12-15.log")
PROJ = Path(r"C:\Users\Ibm\OneDrive\Desktop\OKTIMAS_AI")
RC = "http://127.0.0.1:50067"
REMOTE = "gdrive:OKTIMAS_C_MOVE_2026-12-15"
DRIVE = Path(r"G:\OKTIMAS_C_MOVE_2026-12-15")

ITEMS = [
    (Path(r"C:\OKTIMAS_REPOS"), "OKTIMAS_REPOS"),
    (Path(r"C:\OKTIMAS"), "C_OKTIMAS"),
    (PROJ / "_pylibs", "OKTIMAS_AI__pylibs"),
    (PROJ / "frontend", "OKTIMAS_AI__frontend"),
    (PROJ / "integrations", "OKTIMAS_AI__integrations"),
    (PROJ / "external", "OKTIMAS_AI__external"),
    (PROJ / "external_clones", "OKTIMAS_AI__external_clones"),
    (PROJ / "models", "OKTIMAS_AI__models"),
    (PROJ / "node_modules", "OKTIMAS_AI__node_modules"),
    (PROJ / "claude-skills-collection", "OKTIMAS_AI__claude-skills-collection"),
    (PROJ / "_tmp_resolver_b", "OKTIMAS_AI___tmp_resolver_b"),
    (PROJ / "skills", "OKTIMAS_AI__skills"),
    (PROJ / "skills_world", "OKTIMAS_AI__skills_world"),
    (PROJ / "vendor", "OKTIMAS_AI__vendor"),
]


def log(msg: str) -> None:
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    try:
        with LOG.open("a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError:
        pass


def rc(endpoint: str, payload: dict | None = None) -> dict:
    data = json.dumps(payload or {}).encode()
    req = urllib.request.Request(f"{RC}/{endpoint}", data=data, method="POST")
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


def _is_link(p: Path) -> bool:
    try:
        return p.is_symlink() or bool(os.stat(p, follow_symlinks=False).st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT)
    except OSError:
        return False


def count_src(src: Path) -> tuple[int, int]:
    n = b = 0
    for root, _, files in os.walk(src, onerror=lambda e: None):
        for name in files:
            p = Path(root) / name
            if _is_link(p):
                continue
            try:
                b += p.stat().st_size
                n += 1
            except OSError:
                pass
    return n, b


def move_one(src: Path, name: str) -> tuple[bool, int]:
    if not src.exists():
        log(f"SKIP {src} (not found)")
        return False, 0
    if _is_link(src):
        log(f"SKIP {src} (already a link)")
        return False, 0
    src_n, src_b = count_src(src)
    log(f"ITEM {src} -> {REMOTE}/{name}  ({src_n} files, {src_b / 1048576:.1f} MB)")
    dst_remote = f"{REMOTE}/{name}"
    try:
        job = rc("sync/copy", {"srcFs": str(src), "dstFs": dst_remote, "createEmptySrcDirs": True, "_async": True})
    except Exception as e:  # noqa: BLE001
        log(f"  rc sync/copy start error: {e}")
        return False, 0
    jobid = job.get("jobid")
    log(f"  job {jobid}")
    last = ""
    while True:
        time.sleep(20)
        try:
            st = rc("job/status", {"jobid": jobid})
        except Exception as e:  # noqa: BLE001
            log(f"  status error: {e}")
            continue
        if st.get("finished"):
            ok = st.get("success", False)
            out = st.get("output") or {}
            err = (st.get("error") or "").strip()
            bytes_done = out.get("bytes", 0)
            errs = out.get("errors", 0)
            transfers = out.get("transfers", 0)
            log(f"  finished ok={ok} bytes={bytes_done / 1048576:.1f} MB transfers={transfers} errors={errs} err={err[:300]}")
            verified = bool(ok) and errs == 0 and bytes_done == src_b
            if not verified:
                log(f"  NOT verified (src bytes {src_b}) - source kept")
                return False, 0
            break
        pct = st.get("percentage", 0)
        msg = st.get("output") or {}
        cur = f"  {pct:.0f}% bytes={msg.get('bytes', 0) / 1048576:.1f}MB transfers={msg.get('transfers', 0)}/{src_n}"
        if cur != last:
            log(cur)
            last = cur
    # verified: delete local copy, then junction
    try:
        import shutil
        shutil.rmtree(src)
    except Exception as e:  # noqa: BLE001
        log(f"  local delete error: {e}")
        return False, 0
    target = DRIVE / name
    r = subprocess.run(["cmd", "/c", "mklink", "/J", str(src), str(target)], capture_output=True, text=True)
    log(f"  junction: {r.stdout.strip() or r.stderr.strip()}")
    log(f"  RESULT {src}: VERIFIED, C: freed {src_b / 1048576:.1f} MB")
    return True, src_b


def main() -> int:
    names = sys.argv[1:]
    items = [(s, n) for s, n in ITEMS if not names or n in names]
    log(f"=== START {time.strftime('%Y-%m-%d')} items={len(items)}")
    ok_items = 0
    freed = 0
    for src, name in items:
        ok, b = move_one(src, name)
        if ok:
            ok_items += 1
            freed += b
        log(f"  running total: ok={ok_items} freed={freed / 1073741824:.2f} GB")
    log(f"=== DONE ok={ok_items} freed={freed / 1073741824:.2f} GB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
