"""Static repo inventory for OKTIMAS audit 2026-12-17.

Read-only. Writes JSON to stdout / file given by argv[1].

Collects: sizes, sha256 (files < 3MB), 0-byte files, root debris, temp dirs,
duplicate groups, TODO density, big files, import references.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import time
from collections import defaultdict

ROOT = r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI"

SKIP_DIR_NAMES = {
    ".git", "node_modules", "__pycache__", ".mypy_cache", ".pytest_cache",
    ".ruff_cache", ".venv", "venv", "site-packages", "dist-info",
    ".dsh", "browser_profile",
}
# directories we still walk but flag
MAX_HASH = 3 * 1024 * 1024
BIG = 5 * 1024 * 1024

RE_TODO = re.compile(r"\b(TODO|FIXME|XXX|HACK)\b")
RE_STUB_OK = re.compile(r"return\s*\{\s*[\"']ok[\"']\s*:\s*True\s*\}\s*$", re.M)


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    out_path = sys.argv[1] if len(sys.argv) > 1 else "inventory.json"
    t0 = time.time()
    files: list[dict] = []
    dirs: list[str] = []
    errors: list[str] = []
    n = 0
    for dirpath, dirnames, filenames in os.walk(ROOT, topdown=True, onerror=lambda e: errors.append(str(e))):
        dirnames[:] = [d for d in dirnames if d.lower() not in SKIP_DIR_NAMES]
        rel_dir = os.path.relpath(dirpath, ROOT)
        dirs.append(rel_dir)
        n += 1
        if n % 200 == 0:
            print(f"[progress] dirs={n} files={len(files)} t={time.time()-t0:.0f}s", file=sys.stderr, flush=True)
        for fn in filenames:
            full = os.path.join(dirpath, fn)
            try:
                st = os.stat(full)
            except OSError as e:
                errors.append(f"{full}: {e}")
                continue
            rec = {
                "rel": os.path.relpath(full, ROOT).replace("\\", "/"),
                "dir": rel_dir.replace("\\", "/"),
                "name": fn,
                "size": st.st_size,
                "mtime": int(st.st_mtime),
                "sha256": None,
            }
            if st.st_size and st.st_size <= MAX_HASH:
                try:
                    rec["sha256"] = sha256_of(full)
                except OSError as e:
                    errors.append(f"{full}: {e}")
            files.append(rec)

    print(f"[progress] walk done files={len(files)} t={time.time()-t0:.0f}s", file=sys.stderr, flush=True)

    # duplicate groups by sha256
    by_hash: dict[str, list[str]] = defaultdict(list)
    sizes: dict[str, int] = {}
    for f in files:
        if f["sha256"]:
            by_hash[f["sha256"]].append(f["rel"])
            sizes[f["sha256"]] = f["size"]
    dup_groups = [
        {"sha256": h, "size": sizes[h], "paths": sorted(p)}
        for h, p in by_hash.items()
        if len(p) > 1
    ]
    dup_groups.sort(key=lambda g: (-g["size"] * (len(g["paths"]) - 1), g["paths"][0]))

    # zero-byte
    zero = sorted(f["rel"] for f in files if f["size"] == 0)

    # text scanning for .py
    py = [f for f in files if f["name"].endswith((".py", ".pyw"))]
    todo_counts = []
    stubs = []
    for f in py:
        if f["size"] == 0 or f["size"] > MAX_HASH:
            continue
        full = os.path.join(ROOT, f["rel"].replace("/", os.sep))
        try:
            txt = open(full, "r", encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        c = len(RE_TODO.findall(txt))
        if c:
            todo_counts.append({"rel": f["rel"], "count": c, "lines": len(txt.splitlines())})
        s = len(RE_STUB_OK.findall(txt))
        if s:
            stubs.append({"rel": f["rel"], "count": s, "size": f["size"]})
    todo_counts.sort(key=lambda d: -d["count"])
    stubs.sort(key=lambda d: -d["count"])

    big = sorted(
        ({"rel": f["rel"], "size": f["size"], "mb": round(f["size"] / 1048576, 2)}
         for f in files if f["size"] > BIG),
        key=lambda d: -d["size"],
    )

    root_files = sorted(
        ({"rel": f["rel"], "size": f["size"]} for f in files if f["dir"] == "."),
        key=lambda d: d["rel"],
    )
    root_dirs = sorted(d for d in dirs if "/" not in d and d != ".")

    payload = {
        "generated": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "root": ROOT,
        "counts": {
            "files": len(files),
            "dirs": len(dirs),
            "py_files": len(py),
            "zero_byte": len(zero),
            "dup_groups": len(dup_groups),
            "big_files": len(big),
        },
        "errors": errors[:200],
        "zero_byte": zero,
        "root_files": root_files,
        "root_dirs": root_dirs,
        "dup_groups": dup_groups,
        "big_files": big,
        "todo_counts": todo_counts,
        "stubs": stubs,
        "all_files": [{"rel": f["rel"], "size": f["size"], "sha256": f["sha256"]} for f in files],
        "elapsed_s": round(time.time() - t0, 1),
    }
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=1)
    print(f"[done] files={len(files)} dirs={len(dirs)} zero={len(zero)} dupgroups={len(dup_groups)} "
          f"t={time.time()-t0:.0f}s -> {out_path}", file=sys.stderr, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
