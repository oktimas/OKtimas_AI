"""Move OKTIMAS data from C: to the G: cloud drive (CloudStoreX) safely.

For each item: copy -> verify (file count + per-file size) -> if every file is
verified, remove the C: copy and put a junction so the old path still works.
Nothing is deleted before its copy is verified on G:.
"""
from __future__ import annotations

import os
import stat
import shutil
import subprocess
import sys
import time
from pathlib import Path

LOG = Path(r"C:\Users\Ibm\OneDrive\Desktop\OKTIMAS_AI\docs\move_c_oktimas_to_cloud_2026-12-15.log")
DEST_ROOT = Path(r"G:\OKTIMAS_C_MOVE_2026-12-15")
PROJ = Path(r"C:\Users\Ibm\OneDrive\Desktop\OKTIMAS_AI")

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


def _is_link(p: Path) -> bool:
    try:
        return p.is_symlink() or bool(os.stat(p, follow_symlinks=False).st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT)
    except OSError:
        return False


def copy_tree(src: Path, dst: Path) -> tuple[int, int, list[str], int]:
    """Copy files from src to dst. Returns (copied, failed, failed_names, total_bytes)."""
    copied = failed = total = 0
    failed_names: list[str] = []
    for root, dirs, files in os.walk(src, topdown=True, onerror=lambda e: failed_names.append(str(e))):
        rootp = Path(root)
        rel = rootp.relative_to(src)
        (dst / rel).mkdir(parents=True, exist_ok=True)
        for name in files:
            s = rootp / name
            if _is_link(s):
                failed += 1
                failed_names.append(f"LINK {s}")
                continue
            d = dst / rel / name
            try:
                sz = s.stat().st_size
            except OSError as e:
                failed += 1
                failed_names.append(f"STAT {s} :: {e}")
                continue
            try:
                if d.exists() and d.stat().st_size == sz:
                    pass
                else:
                    d.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(s, d)
                if d.stat().st_size != sz:
                    raise OSError(f"size mismatch {d.stat().st_size} != {sz}")
                copied += 1
                total += sz
            except Exception as e:  # noqa: BLE001
                failed += 1
                failed_names.append(f"COPY {s} :: {e}")
            if copied and copied % 200 == 0:
                log(f"    ... {copied} files, {total / 1048576:.1f} MB copied")
            if failed and len(failed_names) % 25 == 0:
                log(f"    ! failures so far: {failed} (last: {failed_names[-1][:160]})")
    return copied, failed, failed_names, total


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


def remove_src_tree(src: Path) -> str | None:
    """Delete the C: copy. Returns error text or None."""
    try:
        shutil.rmtree(src)
        return None
    except Exception as e:  # noqa: BLE001
        return str(e)


def main() -> int:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    DEST_ROOT.mkdir(parents=True, exist_ok=True)
    log(f"=== START {time.strftime('%Y-%m-%d')} items={len(ITEMS)}")
    ok_items = 0
    freed_bytes = 0
    for src, name in ITEMS:
        if not src.exists():
            log(f"SKIP {src} (not found)")
            continue
        if _is_link(src):
            log(f"SKIP {src} (already a link)")
            continue
        dst = DEST_ROOT / name
        log(f"ITEM {src} -> {dst}")
        src_n, src_b = count_src(src)
        log(f"  source: {src_n} files, {src_b / 1048576:.1f} MB")
        t0 = time.time()
        copied, failed, failed_names, total = copy_tree(src, dst)
        log(f"  copy done in {time.time() - t0:.0f}s: copied={copied} failed={failed} bytes={total / 1048576:.1f} MB")
        if failed:
            for f in failed_names[:15]:
                log(f"  FAIL {f[:200]}")
            log(f"  RESULT {src}: NOT verified ({failed} failures) - source kept, no junction")
            continue
        if copied != src_n or total != src_b:
            log(f"  RESULT {src}: count/size mismatch (src {src_n}/{src_b}, dst {copied}/{total}) - source kept")
            continue
        err = remove_src_tree(src)
        if err:
            log(f"  RESULT {src}: source delete error: {err}")
            continue
        try:
            r = subprocess.run(["cmd", "/c", "mklink", "/J", str(src), str(dst)], capture_output=True, text=True)
            log(f"  junction: {r.stdout.strip() or r.stderr.strip()}")
        except Exception as e:  # noqa: BLE001
            log(f"  junction error: {e}")
        ok_items += 1
        freed_bytes += total
        log(f"  RESULT {src}: VERIFIED and moved, C: freed {total / 1048576:.1f} MB (total freed {freed_bytes / 1048576:.1f} MB)")
    log(f"=== DONE items_ok={ok_items} freed={freed_bytes / 1073741824:.2f} GB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
