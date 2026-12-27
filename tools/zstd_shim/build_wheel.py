"""Build the pure-Python ``zstandard`` shim wheel shipped with OKTIMAS.

Usage
-----
    python tools/zstd_shim/build_wheel.py [--out dist]

Why
---
``zstandard`` has no cp315 binary wheel and building it needs MSVC Build
Tools (multi-GB download, admin rights).  CPython 3.14+ ships Zstandard in
the stdlib (``compression.zstd``), so OKTIMAS ships this shim as a
pure-Python wheel that satisfies ``zstandard>=0.23`` for the LangChain
stack without any compiler or extra disk.

The wheel is intentionally *not* uploaded anywhere: it is a local
environment fix, reproducible from this repo.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import sys
import zipfile
from base64 import urlsafe_b64encode
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIST_NAME = "zstandard"
VERSION = "0.25.0"
WHEEL_NAME = f"{DIST_NAME}-{VERSION}-py3-none-any.whl"

METADATA = f"""Metadata-Version: 2.1
Name: {DIST_NAME}
Version: {VERSION}
Summary: Pure-Python zstandard shim backed by CPython stdlib compression.zstd (OKTIMAS env fix)
Home-page: https://docs.python.org/3/library/compression.zstd.html
License: MIT
Requires-Python: >=3.14
Classifier: Programming Language :: Python :: 3
Classifier: Programming Language :: Python :: 3.14
Classifier: Programming Language :: Python :: 3.15
Classifier: Operating System :: Microsoft :: Windows
Description-Content-Type: text/plain

OKTIMAS environment fix.

Upstream ``zstandard`` publishes no cp315 wheel and needs MSVC Build Tools
to compile on Python 3.15 (Windows).  This distribution provides the
public API surface used by ``langsmith``/``langchain-core`` on top of the
CPython 3.14+ standard library module ``compression.zstd`` (PEP 784).

Install order for the LangChain stack on cp315:

    python tools/zstd_shim/build_wheel.py
    pip install dist/zstandard-0.25.0-py3-none-any.whl
    pip install "langchain-core==1.6.13" "langchain==1.4.7" "langgraph==1.2.19"
"""

WHEEL = """Wheel-Version: 1.0
Generator: oktimas-zstd-shim (0.1)
Root-Is-Purelib: true
Tag: py3-none-any
"""


def _hash(data: bytes) -> str:
    digest = hashlib.sha256(data).digest()
    return "sha256=" + urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")


def build(out_dir: Path) -> Path:
    package_dir = HERE / DIST_NAME
    sources = sorted(p for p in package_dir.rglob("*.py"))
    if not sources:
        raise SystemExit(f"no python sources found under {package_dir}")

    dist_info = f"{DIST_NAME}-{VERSION}.dist-info"
    payload: list[tuple[str, bytes]] = []
    payload.append((f"{DIST_NAME}/__init__.py", (package_dir / "__init__.py").read_bytes()))
    for src in sources:
        if src.name == "__init__.py":
            continue
        rel = src.relative_to(HERE).as_posix()
        payload.append((rel, src.read_bytes()))

    payload.append((f"{dist_info}/METADATA", METADATA.encode("utf-8")))
    payload.append((f"{dist_info}/WHEEL", WHEEL.encode("utf-8")))
    payload.append((f"{dist_info}/top_level.txt", (DIST_NAME + "\n").encode("utf-8")))

    record_lines = [f"{name},{_hash(data)},{len(data)}" for name, data in payload]
    record_lines.append(f"{dist_info}/RECORD,,")
    payload.append((f"{dist_info}/RECORD", ("\n".join(record_lines) + "\n").encode("utf-8")))

    out_dir.mkdir(parents=True, exist_ok=True)
    wheel_path = out_dir / WHEEL_NAME
    tmp_path = wheel_path.with_suffix(".whl.tmp")
    with zipfile.ZipFile(tmp_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, data in payload:
            zf.writestr(name, data)
    os.replace(tmp_path, wheel_path)
    return wheel_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out",
        default=str(HERE.parent.parent / "dist"),
        help="output directory for the built wheel (default: <repo>/dist)",
    )
    args = parser.parse_args(argv)
    path = build(Path(args.out))
    print(f"built {path} ({path.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
