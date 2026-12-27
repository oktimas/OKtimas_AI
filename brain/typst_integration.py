"""Typst integration for OKTIMAS.

Typst (MIT) [676] — optional self-hosted typst CLI adapter bridge with OKTIMAS memory.
https://github.com/typst/typst

License: MIT (upstream) — compatible with OKTIMAS (MIT). Clean-room
integration: no upstream source is copied; OKTIMAS-native ops run over the
typst CLI contract.

What OKTIMAS does with it: compile Typst documents (.typ -> PDF) via the
self-hosted typst CLI.

Ops:
    typst_compile(source, output, cli) -> {"ok", "pdf", ...}
    typst_memory_add / typst_memory_search / typst_get_info / is_typst_available
"""

from __future__ import annotations

import logging
import os
import subprocess
import tempfile
from pathlib import Path

_ENV_REQUIRED = ("TYPST_CLI",)


def _env_endpoint() -> str:
    value = ""
    for _key in _ENV_REQUIRED:
        _val = (os.getenv(_key) or "").strip()
        if _val:
            value = _val
            break
    return value


_TYPS_CLI = _env_endpoint()
_TYPS_AVAILABLE = bool(_TYPS_CLI)
_TYPS_IMPORT_ERROR = None if _TYPS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Typst adapter"
)

_LOGGER = logging.getLogger("oktimas.typst")


def is_typst_available() -> bool:
    """Return True when the self-hosted typst CLI is configured."""
    return _TYPS_AVAILABLE


def typst_memory_add(text: str, namespace: str = "typst") -> str:
    """Store one artefact (compile output / trace) in the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def typst_memory_search(query: str, namespace: str = "typst", k: int = 3) -> list:
    """Recall stored Typst artefacts relevant to the query."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def typst_compile(source: str = "", output: str = "", cli: str = "") -> dict:
    """Compile a .typ source to PDF via the self-hosted typst CLI. Never raises."""
    exe = (cli or _TYPS_CLI or "").strip()
    if not exe:
        return {"ok": False, "slug": "typst/typst", "error": "TYPST_CLI not set",
                "available": False,
                "message": "set TYPST_CLI to enable the typst adapter"}
    src_text = str(source or "").strip()
    if not src_text:
        return {"ok": False, "slug": "typst/typst", "error": "empty typst source"}
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "document.typ"
        src.write_text(src_text, encoding="utf-8")
        out = Path(output) if output else Path(td) / "document.pdf"
        try:
            proc = subprocess.run([exe, "compile", str(src), str(out)],
                                   capture_output=True, text=True, timeout=60)
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "slug": "typst/typst",
                    "error": "%s: %s" % (type(exc).__name__, exc)}
        if proc.returncode != 0:
            return {"ok": False, "slug": "typst/typst",
                    "error": "typst compile failed rc=%s %s" % (proc.returncode, (proc.stderr or "").strip()[:400]),
                    "returncode": proc.returncode}
        size = out.stat().st_size if out.exists() else -1
        return {"ok": True, "slug": "typst/typst", "pdf": str(out), "bytes": size,
                "source_bytes": len(src_text)}


def typst_get_info() -> dict:
    """Return Typst integration info for discovery/registry."""
    return {
        "name": "Typst",
        "repo": "https://github.com/typst/typst",
        "license": "MIT",
        "kind": "adapter",
        "available": _TYPS_AVAILABLE,
        "load_error": _TYPS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "cli": _TYPS_CLI,
        "capabilities": [
            "is_typst_available",
            "typst_compile",
            "typst_memory_add",
            "typst_memory_search",
            "typst_get_info",
        ],
    }


__all__ = [
    "is_typst_available",
    "typst_compile",
    "typst_memory_add",
    "typst_memory_search",
    "typst_get_info",
]

if _TYPS_AVAILABLE:
    _LOGGER.info("Typst adapter configured")
else:
    _LOGGER.debug("Typst adapter not configured")
