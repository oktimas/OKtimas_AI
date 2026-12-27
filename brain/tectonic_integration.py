"""Tectonic integration for OKTIMAS.

Tectonic (Apache-2.0) [83] — optional self-hosted tectonic CLI adapter bridge with OKTIMAS memory.
https://github.com/tectonic-typesetting/tectonic

License: Apache-2.0 (upstream) — compatible with OKTIMAS (MIT). Clean-room
integration: no upstream source is copied; OKTIMAS-native ops run over the
tectonic CLI contract.

What OKTIMAS does with it: compile LaTeX documents to PDF via the self-hosted
tectonic CLI.

Ops:
    tectonic_compile(source_path, cli) -> {"ok", "pdf", ...}
    tectonic_memory_add / tectonic_memory_search / tectonic_get_info / is_tectonic_available
"""

from __future__ import annotations

import logging
import os
import subprocess
from pathlib import Path

_ENV_REQUIRED = ("TECTONIC_CLI",)
_TECTONIC_CLI = ""


def _env_endpoint() -> str:
    value = ""
    for _key in _ENV_REQUIRED:
        _val = (os.getenv(_key) or "").strip()
        if _val:
            value = _val
            break
    return value


_TECTONIC_CLI = _env_endpoint()
_TECTONIC_AVAILABLE = bool(_TECTONIC_CLI)
_TECTONIC_IMPORT_ERROR = None if _TECTONIC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tectonic adapter"
)

_LOGGER = logging.getLogger("oktimas.tectonic")


def is_tectonic_available() -> bool:
    """Return True when the self-hosted tectonic CLI is configured."""
    return _TECTONIC_AVAILABLE


def tectonic_memory_add(text: str, namespace: str = "tectonic") -> str:
    """Store one artefact (compile output / trace) in the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tectonic_memory_search(query: str, namespace: str = "tectonic", k: int = 3) -> list:
    """Recall stored Tectonic artefacts relevant to the query."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tectonic_compile(source_path: str = "", cli: str = "") -> dict:
    """Compile a .tex file via the self-hosted tectonic CLI. Never raises."""
    exe = (cli or _TECTONIC_CLI or "").strip()
    if not exe:
        return {"ok": False, "slug": "tectonic-typesetting/tectonic", "error": "TECTONIC_CLI not set",
                "available": False,
                "message": "set TECTONIC_CLI to enable the tectonic adapter"}
    src_path = str(source_path or "").strip()
    if not src_path:
        return {"ok": False, "slug": "tectonic-typesetting/tectonic", "error": "source path required"}
    src = Path(src_path)
    if not src.exists():
        return {"ok": False, "slug": "tectonic-typesetting/tectonic", "error": "source file not found: %s" % src_path}
    pdf = src.with_suffix(".pdf")
    try:
        proc = subprocess.run([exe, str(src)], capture_output=True, text=True, timeout=120)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "slug": "tectonic-typesetting/tectonic",
                "error": "%s: %s" % (type(exc).__name__, exc)}
    if proc.returncode != 0:
        return {"ok": False, "slug": "tectonic-typesetting/tectonic",
                "error": "tectonic compile failed rc=%s %s" % (proc.returncode, (proc.stderr or "").strip()[:400]),
                "returncode": proc.returncode}
    size = pdf.stat().st_size if pdf.exists() else -1
    return {"ok": True, "slug": "tectonic-typesetting/tectonic", "pdf": str(pdf), "bytes": size,
            "source": src_path}


def tectonic_get_info() -> dict:
    """Return Tectonic integration info for discovery/registry."""
    return {
        "name": "tectonic",
        "repo": "https://github.com/tectonic-typesetting/tectonic",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _TECTONIC_AVAILABLE,
        "load_error": _TECTONIC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "cli": _TECTONIC_CLI,
        "capabilities": [
            "is_tectonic_available",
            "tectonic_compile",
            "tectonic_memory_add",
            "tectonic_memory_search",
            "tectonic_get_info",
        ],
    }


__all__ = [
    "is_tectonic_available",
    "tectonic_compile",
    "tectonic_memory_add",
    "tectonic_memory_search",
    "tectonic_get_info",
]

if _TECTONIC_AVAILABLE:
    _LOGGER.info("Tectonic adapter configured")
else:
    _LOGGER.debug("Tectonic adapter not configured")
