"""Move OKTIMAS data from D:, C: and F: (USB) to the Google Drive mounts (G: ... Z:).

No disk staging (D: is full, C: has little room): each chunk is zipped straight
to a cloud drive while sha256 runs over the written bytes, then the zip is
read back and compared. Only after a match are the source files of that chunk
deleted.

Chunks are capped by size (600 MB source) and by count (20,000 files) so one
small zip never holds a million tiny files. Items are processed one by one and
files are walked lazily, so a stopped run resumes from what is left on disk.
"""
from __future__ import annotations

import hashlib
import os
import stat
import shutil
import sys
import threading
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

LOG = Path(r"C:\Users\Ibm\OneDrive\Desktop\OKTIMAS_AI\docs\move_all_oktimas_2026-12-16.log")
STAGE = Path(r"D:\_cloudstage_2026-12-16")

def _stage_root() -> Path:
    """Stage on the local disk with more free space (D: or C:).

    C: is kept for the protected apps, so staging prefers D: unless C: has
    clearly more room.
    """
    best = None
    for base in ("D:\\", "C:\\"):
        try:
            u = shutil.disk_usage(base)
        except OSError:
            continue
        if best is None or u.free > best[1]:
            best = (base, u.free)
    return Path(best[0]) if best else Path("D:\\")
SUBDIR = "OKTIMAS_MOVE_2026-12-16"
DRIVES = ["V:", "W:", "Q:", "Z:", "Y:", "T:", "S:", "R:", "O:", "G:", "X:"]  # U: mount dead, skip
RUN_TAG = "r9"  # unique part names for this run (do not overwrite older verified zips)
MAX_BYTES = 600 * 1048576
MAX_FILES = 20000
WORKERS = 1
MAX_PENDING = 2

LA = Path(r"C:\Users\Ibm\AppData\Local")
F = Path("F:/")
D = Path("D:/")

ITEMS: list[tuple[Path, str, bool]] = [
    # C: OKTIMAS items (prioritized to free C: drive first)
    (Path(r"C:\OKTIMAS_REPOS_948"), "C__OKTIMAS_REPOS_948", False),
    (LA / "oktimas_doc_engines", "C__oktimas_doc_engines", False),
    (Path(r"C:\OKTIMAS_REPOS_650D_SRC"), "C__OKTIMAS_REPOS_650D_SRC", False),
    (Path(r"C:\OKTIMAS_REPOS_650D"), "C__OKTIMAS_REPOS_650D", False),
    (Path(r"C:\OKTIMAS_REPOS_TREELESS"), "C__OKTIMAS_REPOS_TREELESS", False),
    (Path(r"C:\OKTIMAS_REPOS_650V11"), "C__OKTIMAS_REPOS_650V11", False),
    (Path(r"C:\OKTIMAS_REPOS_650M_SRC"), "C__OKTIMAS_REPOS_650M_SRC", False),
    (Path(r"C:\OKTIMAS_REPOS_650GK_SRC"), "C__OKTIMAS_REPOS_650GK_SRC", False),
    (Path(r"C:\OKTIMAS_REPOS_650M"), "C__OKTIMAS_REPOS_650M", False),
    (Path(r"C:\OKTIMAS_REPOS_650D_META"), "C__OKTIMAS_REPOS_650D_META", False),
    (Path(r"C:\_oktimas_bundle_tmp"), "C___oktimas_bundle_tmp", False),
    (Path(r"C:\OKTIMAS_SRC_BUNDLES"), "C__OKTIMAS_SRC_BUNDLES", False),
    (Path(r"C:\OKTIMAS_REPOS_650P"), "C__OKTIMAS_REPOS_650P", False),
    # D: OKTIMAS work first
    (D / "OKTIMAS_CLONES", "D__OKTIMAS_CLONES", False),
    (D / "OKTIMAS_LIVE", "D__OKTIMAS_LIVE", False),
    (D / "OKTIMAS_REPOS", "D__OKTIMAS_REPOS", False),
    (D / "OKTIMAS_REPOS_650E", "D__OKTIMAS_REPOS_650E", False),
    (D / "OKTIMAS_REPOS_META", "D__OKTIMAS_REPOS_META", False),
    (D / "OKTIMAS_REPOS_168", "D__OKTIMAS_REPOS_168", False),
    (D / "OKTIMAS_REPOS_650GK", "D__OKTIMAS_REPOS_650GK", False),
    (D / "OKTIMAS_REPOS_650J", "D__OKTIMAS_REPOS_650J", False),
    (D / "OKTIMAS_research", "D__OKTIMAS_research", False),
    (D / "oktimas_scratch", "D__oktimas_scratch", False),
    (D / "oktimas_workspace", "D__oktimas_workspace", False),
    (D / "oktimas_wheels", "D__oktimas_wheels", False),
    (D / "oktimas_backups", "D__oktimas_backups", False),
    (D / "oktimas_envfix_venv", "D__oktimas_envfix_venv", False),
    (D / "oktimas_test_tmp", "D__oktimas_test_tmp", False),
    (D / "opencode_tmp", "D__opencode_tmp", False),
    (D / "OKTIMAS_REPOS$(echo atfortes", "D__OKTIMAS_REPOS_atfortes", False),
    (D / "OKTIMAS_REPOS$(echo awesomedata", "D__OKTIMAS_REPOS_awesomedata", False),
    (D / "OKTIMAS_REPOS$(echo kaushikb11", "D__OKTIMAS_REPOS_kaushikb11", False),
    (D / "OKTIMAS_REPOS_210", "D__OKTIMAS_REPOS_210", False),
    (D / "OKTIMAS_REPOS_210_SRC", "D__OKTIMAS_REPOS_210_SRC", False),
    (D / "OKTIMAS_REPOS_650B", "D__OKTIMAS_REPOS_650B", False),
    (D / "OKTIMAS_REPOS_650D_SRC", "D__OKTIMAS_REPOS_650D_SRC", False),
    # F: (USB)
    (F / "AGENT_ARCHIVES", "F__AGENT_ARCHIVES", True),
    (F / "OKTIMAS_REPOS", "F__OKTIMAS_REPOS", False),
    (F / "OKTIMAS_EMPIRE", "F__OKTIMAS_EMPIRE", False),
    (F / "OKTIMAS_FROM_C", "F__OKTIMAS_FROM_C", False),
    (F / "OKTIMAS_META", "F__OKTIMAS_META", False),
    (F / "OKTIMAS_REPOS_905", "F__OKTIMAS_REPOS_905", False),
    (F / "OKTIMAS_BACKUPS", "F__OKTIMAS_BACKUPS", False),
    (F / "AGENT_REPOS", "F__AGENT_REPOS", False),
    (F / "OKTIMAS_REPOS_911", "F__OKTIMAS_REPOS_911", False),
    (F / "OKTIMAS_REPOS_650B", "F__OKTIMAS_REPOS_650B", False),
    (F / "OKTIMAS_REPOS_W650C", "F__OKTIMAS_REPOS_W650C", False),
    (F / "OKTIMAS_REPOS_650D", "F__OKTIMAS_REPOS_650D", False),
    (F / "OKTIMAS_REPOS_948", "F__OKTIMAS_REPOS_948", False),
]

_lock = threading.Lock()
_busy: set[str] = set()


def log(msg: str) -> None:
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    with _lock:
        try:
            print(line, flush=True)
        except OSError:
            pass  # C: full: a failed stdout write must not kill the mover
        try:
            with LOG.open("a", encoding="utf-8") as f:
                f.write(line + "\n")
        except OSError:
            pass


# User order 2026-12-18: these apps and their data stay on C:, never move them.
PROTECTED_PROJECT = Path(r"C:\Users\Ibm\OneDrive\Desktop\OKTIMAS_AI")
PROTECTED_JSON = PROTECTED_PROJECT / "brain" / "data" / "c_apps_protected.json"


def _protected_paths() -> list[str]:
    try:
        import json
        data = json.loads(PROTECTED_JSON.read_text(encoding="utf-8"))
        out = []
        for paths in (data.get("apps") or {}).values():
            out.extend(p.lower() for p in paths if isinstance(p, str))
        return out
    except Exception:
        return [
            r"c:\users\ibm\appdata\local\programs",
            r"c:\program files\google\chrome",
        ]


_PROTECTED = _protected_paths()


def _is_protected(p) -> bool:
    s = str(p).replace("/", "\\").lower()
    return any(s == x or s.startswith(x + "\\") for x in _PROTECTED)


def _is_link(p: Path) -> bool:
    try:
        return bool(os.stat(p, follow_symlinks=False).st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT)
    except OSError:
        return True


def sha256_file(path: Path, chunk: int = 8 * 1024 * 1024) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


class HashingWriter:
    """Sequential writer: passes bytes to the cloud file and hashes them."""

    def __init__(self, f):
        self._f = f
        self.h = hashlib.sha256()
        self.size = 0

    def write(self, data):
        n = self._f.write(data)
        self.h.update(data[:n])
        self.size += n
        return n

    def flush(self):
        self._f.flush()

    def tell(self):
        return self.size

    def writable(self):
        return True

    def seekable(self):
        return False


def pick_drive(needed: int, timeout_s: int = 600) -> str | None:
    t0 = time.time()
    while True:
        with _lock:
            for d in DRIVES:
                if d in _busy:
                    continue
                try:
                    u = shutil.disk_usage(Path(d + "\\"))
                except OSError:
                    continue
                if u.free > needed + 200 * 1048576:
                    _busy.add(d)
                    return d
        if time.time() - t0 > timeout_s:
            return None
        time.sleep(10)


def release_drive(d: str) -> None:
    with _lock:
        _busy.discard(d)


def move_chunk(args: tuple[str, list[tuple[Path, str]], bool, int, int]) -> tuple[bool, int]:
    item_name, chunk, stored, idx, total = args
    label = f"{item_name}_{RUN_TAG}_part{idx:03d}"
    log(f"CHUNK {label}: {len(chunk)} files, {total / 1048576:.1f} MB")
    drive = pick_drive(total + 64 * 1048576)
    if not drive:
        log(f"  [{label}] NO FREE CLOUD DRIVE - source kept")
        return False, 0
    remote = Path(drive + "\\") / SUBDIR / f"{label}.zip"
    t0 = time.time()
    try:
        try:
            remote.parent.mkdir(parents=True, exist_ok=True)
        except Exception as e:  # noqa: BLE001
            log(f"  [{label}] MKDIR FAIL: {e} - source kept")
            return False, 0
        need = max(1200 * 1048576, total + 300 * 1048576)
        w0 = time.time()
        stage_root = STAGE.parent.anchor or (str(STAGE.parent) + "\\")
        while shutil.disk_usage(stage_root).free < need:
            if time.time() - w0 > 900:
                log(f"  [{label}] LOW D: SPACE - source kept")
                return False, 0
            time.sleep(15)
        mode = zipfile.ZIP_STORED if stored else zipfile.ZIP_DEFLATED
        zpath = STAGE / f"{label}.zip"
        try:
            if zpath.exists():
                zpath.unlink()
            with zipfile.ZipFile(zpath, "w", mode, allowZip64=True, compresslevel=None if stored else 1) as z:
                for p, arc in chunk:
                    z.write(p, arc)
            zip_size = zpath.stat().st_size
            local_hash = sha256_file(zpath)
            log(f"  [{label}] zipped local {time.time() - t0:.0f}s ({zip_size / 1048576:.1f} MB)")
            # CloudStoreX VFS cache lives on C:; wait for free space before writing to the mount.
            wc = time.time()
            while True:
                try:
                    if shutil.disk_usage("C:\\").free >= 1200 * 1048576:
                        break
                except OSError:
                    break
                if time.time() - wc > 1200:
                    log(f"  [{label}] LOW C: SPACE (vfs cache) - source kept")
                    try:
                        zpath.unlink()
                    except OSError:
                        pass
                    return False, 0
                time.sleep(10)
            t1 = time.time()
            shutil.copyfile(zpath, remote)
            up = max(time.time() - t1, 1)
            log(f"  [{label}] uploaded to {drive} in {up:.0f}s ({zip_size / 1048576:.1f} MB, {zip_size / 1048576 / up:.2f} MB/s)")
        except Exception as e:  # noqa: BLE001
            log(f"  [{label}] ZIP/UPLOAD ERROR: {e} - source kept")
            try:
                zpath.unlink()
            except OSError:
                pass
            return False, 0
        try:
            remote_hash = sha256_file(remote)
        except Exception as e:  # noqa: BLE001
            log(f"  [{label}] READBACK FAIL: {e} - source kept")
            return False, 0
        if remote_hash != local_hash:
            log(f"  [{label}] HASH MISMATCH local={local_hash[:16]} remote={remote_hash[:16]} - source kept")
            try:
                remote.unlink()
            except OSError:
                pass
            return False, 0
        log(f"  [{label}] sha256 OK on {drive}")
        try:
            zpath.unlink()
        except OSError:
            pass
        for p, _ in chunk:
            try:
                os.chmod(p, stat.S_IWRITE)
                p.unlink()
            except OSError as e:
                log(f"  [{label}] delete error {p}: {e}")
        log(f"  RESULT {label}: MOVED+VERIFIED to {drive}, freed {total / 1048576:.1f} MB")
        return True, total
    finally:
        release_drive(drive)


def main() -> int:
    global STAGE
    names = set(sys.argv[1:])
    STAGE = _stage_root() / STAGE.name
    STAGE.mkdir(parents=True, exist_ok=True)
    log(f"=== START {time.strftime('%Y-%m-%d %H:%M')}")
    total_freed = 0
    total_ok = 0
    total_fail = 0
    for src, name, stored in ITEMS:
        if names and name not in names:
            continue
        if not src.exists():
            log(f"SKIP {src} (not found)")
            continue
        if _is_protected(src):
            log(f"SKIP {src} (PROTECTED: must stay on C:)")
            continue
        log(f"ITEM {src}")
        pending: list = []
        chunk: list[tuple[Path, str]] = []
        csize = 0
        idx = 0
        with ThreadPoolExecutor(max_workers=WORKERS) as ex:
            def flush(wait_all: bool = False):
                nonlocal chunk, csize, idx, pending, total_freed, total_ok, total_fail
                if not chunk:
                    return
                idx += 1
                fut = ex.submit(move_chunk, (name, chunk, stored, idx, csize))
                pending.append(fut)
                chunk, csize = [], 0
                limit = 0 if wait_all else MAX_PENDING
                while len(pending) > limit:
                    fdone = pending.pop(0)
                    ok, b = fdone.result()
                    if ok:
                        total_ok += 1
                        total_freed += b
                    else:
                        total_fail += 1
                    log(f"  progress: ok={total_ok} fail={total_fail} freed={total_freed / 1073741824:.2f} GB")

            for root, dirs, fnames in os.walk(src, onerror=lambda e: None):
                rootp = Path(root)
                rel = rootp.relative_to(src)
                for fn in fnames:
                    p = rootp / fn
                    if _is_link(p) or _is_protected(p):
                        continue
                    try:
                        s = p.stat().st_size
                    except OSError:
                        continue
                    arc = str(Path(rel) / fn).replace("\\", "/")
                    chunk.append((p, arc))
                    csize += s
                    if csize >= MAX_BYTES or len(chunk) >= MAX_FILES:
                        flush()
            flush(wait_all=True)
        # remove now-empty source folder
        try:
            if src.exists():
                for root, dirs, files in os.walk(src, topdown=False):
                    try:
                        if not os.listdir(root):
                            os.rmdir(root)
                    except OSError:
                        pass
                if src.exists() and not os.listdir(src):
                    os.rmdir(src)
                    log(f"REMOVED empty source {src}")
                else:
                    left = sum(len(f) for _, _, f in os.walk(src))
                    log(f"PARTIAL {src}: {left} files still on disk (not moved)")
        except OSError as e:
            log(f"cleanup {src}: {e}")
    log(f"=== DONE ok_chunks={total_ok} fail_chunks={total_fail} freed={total_freed / 1073741824:.2f} GB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
