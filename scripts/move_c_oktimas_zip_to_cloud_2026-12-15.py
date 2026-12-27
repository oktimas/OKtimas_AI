"""Move OKTIMAS data from C: to the Google Drive mounts (G:, S: ... Z:) as verified zips.

Per item: zip to D: staging -> upload zip to a cloud drive -> read the zip back
from the cloud drive and compare sha256 with the local zip -> only then delete
the C: source and the staging zip.

Several items upload at the same time, one per cloud drive (each is a
separate Google account).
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

LOG = Path(r"C:\Users\Ibm\OneDrive\Desktop\OKTIMAS_AI\docs\move_c_oktimas_zip_2026-12-16.log")
STAGE = Path(r"D:\_cloudstage_2026-12-16")
SUBDIR = "OKTIMAS_C_MOVE_2026-12-16"
PROJ = Path(r"C:\Users\Ibm\OneDrive\Desktop\OKTIMAS_AI")
DRIVES = ["G:", "S:", "T:", "U:", "V:", "W:", "X:", "Y:", "Z:"]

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

_lock = threading.Lock()


def log(msg: str) -> None:
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    with _lock:
        print(line, flush=True)
        try:
            with LOG.open("a", encoding="utf-8") as f:
                f.write(line + "\n")
        except OSError:
            pass


def _is_link(p: Path) -> bool:
    try:
        return p.is_symlink() or bool(os.stat(p, follow_symlinks=False).st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT)
    except OSError:
        return False


def sha256_file(path: Path, chunk: int = 8 * 1024 * 1024) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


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


def rmtree_force(path: Path) -> None:
    """Delete a tree even when files are read-only (git pack files)."""
    def on_err(func, p, exc):
        try:
            os.chmod(p, stat.S_IWRITE)
            func(p)
        except Exception:  # noqa: BLE001
            raise exc

    for root, dirs, files in os.walk(path):
        for d in dirs:
            try:
                os.chmod(Path(root) / d, stat.S_IWRITE)
            except OSError:
                pass
        for f in files:
            try:
                os.chmod(Path(root) / f, stat.S_IWRITE)
            except OSError:
                pass
    shutil.rmtree(path, onexc=on_err)


def zip_item(src: Path, zpath: Path) -> tuple[int, int, list[str]]:
    n = b = 0
    errs: list[str] = []
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, compresslevel=1, allowZip64=True) as z:
        for root, dirs, files in os.walk(src, onerror=lambda e: errs.append(str(e))):
            rootp = Path(root)
            rel = rootp.relative_to(src)
            for name in files:
                s = rootp / name
                if _is_link(s):
                    continue
                arc = str(Path(rel) / name).replace("\\", "/")
                try:
                    z.write(s, arc)
                    n += 1
                    b += s.stat().st_size
                except Exception as e:  # noqa: BLE001
                    errs.append(f"{s} :: {e}")
                if n and n % 500 == 0:
                    log(f"    zip {zpath.name}... {n} files, {b / 1048576:.1f} MB")
    return n, b, errs


_drive_counter = 0


def pick_drive(needed_bytes: int) -> str | None:
    global _drive_counter
    with _lock:
        start = _drive_counter
        _drive_counter += 1
    order = DRIVES[start % len(DRIVES):] + DRIVES[:start % len(DRIVES)]
    for d in order:
        try:
            u = shutil.disk_usage(Path(d + "\\"))
        except OSError:
            continue
        if u.free > needed_bytes + 300 * 1048576:
            return d
    return None


def move_one(args: tuple[Path, str]) -> tuple[bool, int]:
    src, name = args
    if not src.exists():
        log(f"SKIP {src} (not found)")
        return False, 0
    if _is_link(src):
        log(f"SKIP {src} (already a link)")
        return False, 0
    src_n, src_b = count_src(src)
    zpath = STAGE / f"{name}.zip"
    if zpath.exists():
        zpath.unlink()
    log(f"ITEM {src}  ({src_n} files, {src_b / 1048576:.1f} MB)")
    t0 = time.time()
    try:
        zn, zb, zerrs = zip_item(src, zpath)
    except Exception as e:  # noqa: BLE001
        log(f"  ZIP ERROR {name}: {e}")
        return False, 0
    zip_mb = zpath.stat().st_size / 1048576 if zpath.exists() else 0
    log(f"  [{name}] zip done in {time.time() - t0:.0f}s: files={zn} srcMB={zb / 1048576:.1f} zipMB={zip_mb:.1f} errs={len(zerrs)}")
    if zerrs:
        for e in zerrs[:10]:
            log(f"  ZIPFAIL {name}: {e[:200]}")
        return False, 0
    if zn != src_n:
        log(f"  [{name}] NOT moved (zipped {zn} of {src_n} files) - source kept")
        return False, 0
    drive = pick_drive(zpath.stat().st_size)
    if not drive:
        log(f"  [{name}] NO FREE CLOUD DRIVE for {zip_mb:.0f} MB - source kept")
        return False, 0
    remote = Path(drive + "\\") / SUBDIR / f"{name}.zip"
    local_hash = sha256_file(zpath)
    t1 = time.time()
    try:
        remote.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(zpath, remote)
        up = (time.time() - t1)
        log(f"  [{name}] uploaded to {drive} in {up:.0f}s ({remote.stat().st_size / 1048576:.1f} MB, {remote.stat().st_size / 1048576 / max(up, 1):.2f} MB/s)")
    except Exception as e:  # noqa: BLE001
        log(f"  [{name}] UPLOAD FAIL: {e} - source kept")
        return False, 0
    try:
        remote_hash = sha256_file(remote)
    except Exception as e:  # noqa: BLE001
        log(f"  [{name}] READBACK FAIL: {e} - source kept")
        return False, 0
    if remote_hash != local_hash:
        log(f"  [{name}] HASH MISMATCH local={local_hash[:16]} remote={remote_hash[:16]} - source kept")
        return False, 0
    log(f"  [{name}] sha256 OK on {drive} (upload verified)")
    try:
        rmtree_force(src)
    except Exception as e:  # noqa: BLE001
        log(f"  [{name}] local delete error: {e}")
        return False, 0
    try:
        zpath.unlink()
    except OSError:
        pass
    log(f"  RESULT {name}: MOVED+VERIFIED to {drive}, C: freed {src_b / 1048576:.1f} MB")
    return True, src_b


def main() -> int:
    names = sys.argv[1:]
    items = [(s, n) for s, n in ITEMS if not names or n in names]
    STAGE.mkdir(parents=True, exist_ok=True)
    log(f"=== START {time.strftime('%Y-%m-%d')} items={len(items)}")
    ok_items = 0
    freed = 0
    with ThreadPoolExecutor(max_workers=3) as ex:
        for ok, b in ex.map(move_one, items):
            if ok:
                ok_items += 1
                freed += b
            log(f"  running total: ok={ok_items} freed={freed / 1073741824:.2f} GB")
    log(f"=== DONE ok={ok_items} freed={freed / 1073741824:.2f} GB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
