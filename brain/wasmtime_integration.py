"""Wasmtime integration for OKTIMAS.

Wasmtime runs WebAssembly modules with OS-level sandboxing, which makes it a
good fit for executing untrusted snippets without a full container. This module
inspects .wasm artifacts offline and only executes when the CLI is installed.

License: Apache-2.0 WITH LLVM-exception (compatible with OKTIMAS)
Original: https://github.com/bytecodealliance/wasmtime
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import shutil

_WASMTIME_BIN = shutil.which("wasmtime")
_WASMTIME_AVAILABLE = bool(_WASMTIME_BIN)
_WASM_MAGIC = b"\x00asm"

_logger = logging.getLogger("oktimas.wasmtime")


def is_wasmtime_available() -> bool:
    """Check if the wasmtime CLI is on PATH."""
    return _WASMTIME_AVAILABLE


def wasmtime_get_info() -> dict:
    """Return Wasmtime integration info."""
    return {
        "name": "Wasmtime",
        "url": "https://github.com/bytecodealliance/wasmtime",
        "license": "Apache-2.0 WITH LLVM-exception",
        "available": _WASMTIME_AVAILABLE,
        "binary": _WASMTIME_BIN or "",
        "kind": "WebAssembly runtime sandbox",
        "capabilities": ["inspect"],
        "functions": [
            "is_wasmtime_available",
            "wasmtime_get_info",
            "wasmtime_inspect",
            "wasmtime_memory_add",
            "wasmtime_memory_search",
        ],
    }


def wasmtime_inspect(path: str) -> dict:
    """Validate a .wasm file (magic + version) and hash it. Never executes it."""
    if not path:
        return {"ok": False, "error": "path required"}
    if not os.path.exists(path):
        return {"ok": False, "error": f"not found: {path}"}

    size = os.path.getsize(path)
    with open(path, "rb") as f:
        head = f.read(8)
    if len(head) < 8 or head[:4] != _WASM_MAGIC:
        return {"ok": False, "error": "not a WebAssembly module (bad magic)", "bytes": size}

    version = int.from_bytes(head[4:8], "little")
    if version != 1:
        return {"ok": False, "error": f"unsupported wasm version {version}", "bytes": size}

    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)

    return {
        "ok": True,
        "path": os.path.abspath(path),
        "bytes": size,
        "wasm_version": version,
        "sha256": h.hexdigest(),
        "run_command": f'"{_WASMTIME_BIN}" run "{os.path.abspath(path)}"' if _WASMTIME_BIN else "",
        "available": _WASMTIME_AVAILABLE,
        "note": "inspection only; this call never executes the module",
    }


def wasmtime_inspect_json(path: str) -> str:
    """JSON wrapper used by the tool registry."""
    return json.dumps(wasmtime_inspect(path), ensure_ascii=False, indent=2)


def wasmtime_memory_add(text: str, namespace: str = "wasmtime") -> str:
    """Store a sandbox note in the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wasmtime_memory_search(query: str, namespace: str = "wasmtime", k: int = 3) -> list:
    """Search sandbox notes via the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_wasmtime_available",
    "wasmtime_get_info",
    "wasmtime_inspect",
    "wasmtime_inspect_json",
    "wasmtime_memory_add",
    "wasmtime_memory_search",
]

if _WASMTIME_AVAILABLE:
    _logger.info("Wasmtime integration loaded (binary present)")
else:
    _logger.debug("wasmtime not found - inspection-only mode")
