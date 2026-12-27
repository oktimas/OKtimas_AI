"""D2 integration for OKTIMAS.

D2 (MIT) [87] — optional self-hosted D2 CLI adapter bridge with OKTIMAS memory.
https://github.com/terrastruct/d2

License: MIT (upstream) — compatible with OKTIMAS (MIT). Clean-room
integration: no upstream source is copied; OKTIMAS-native ops run over the
D2 CLI contract.

What OKTIMAS does with it: compile D2 diagram sources (.d2 -> SVG) via the
self-hosted D2 CLI.

Ops:
    d2_compile(source_path, output, cli) -> {"ok", "output", ...}
    d2_memory_add / d2_memory_search / d2_get_info / is_d2_available
"""

from __future__ import annotations

import logging
import os
import subprocess
from pathlib import Path

_ENV_REQUIRED = ("D2_CLI",)
_D2_CLI = ""


def _env_endpoint() -> str:
    value = ""
    for _key in _ENV_REQUIRED:
        _val = (os.getenv(_key) or "").strip()
        if _val:
            value = _val
            break
    return value


_D2_CLI = _env_endpoint()
_D2_AVAILABLE = bool(_D2_CLI)
_D2_IMPORT_ERROR = None if _D2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the d2 adapter"
)

_LOGGER = logging.getLogger("oktimas.d2")


def is_d2_available() -> bool:
    """Return True when the self-hosted D2 CLI is configured."""
    return _D2_AVAILABLE


def d2_memory_add(text: str, namespace: str = "d2") -> str:
    """Store one artefact (compile output / trace) in the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def d2_memory_search(query: str, namespace: str = "d2", k: int = 3) -> list:
    """Recall stored D2 artefacts relevant to the query."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def d2_compile(source_path: str = "", output: str = "", cli: str = "") -> dict:
    """Compile a D2 source via the self-hosted D2 CLI. Never raises."""
    exe = (cli or _D2_CLI or "").strip()
    if not exe:
        return {"ok": False, "slug": "terrastruct/d2", "error": "D2_CLI not set",
                "available": False,
                "message": "set D2_CLI to enable the d2 adapter"}
    src_path = str(source_path or "").strip()
    if not src_path:
        return {"ok": False, "slug": "terrastruct/d2", "error": "source path required"}
    src = Path(src_path)
    if not src.exists():
        return {"ok": False, "slug": "terrastruct/d2", "error": "source file not found: %s" % src_path}
    out = str(output) if output else src.with_suffix(".svg")
    try:
        proc = subprocess.run([exe, str(src)], capture_output=True, text=True, timeout=60)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "slug": "terrastruct/d2",
                "error": "%s: %s" % (type(exc).__name__, exc)}
    if proc.returncode != 0:
        return {"ok": False, "slug": "terrastruct/d2",
                "error": "d2 compile failed rc=%s %s" % (proc.returncode, (proc.stderr or "").strip()[:400]),
                "returncode": proc.returncode}
    return {"ok": True, "slug": "terrastruct/d2", "output": out}


def d2_get_info() -> dict:
    """Return D2 integration info for discovery/registry."""
    return {
        "name": "d2",
        "repo": "https://github.com/terrastruct/d2",
        "license": "MIT",
        "kind": "adapter",
        "available": _D2_AVAILABLE,
        "load_error": _D2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "cli": _D2_CLI,
        "capabilities": [
            "is_d2_available",
            "d2_compile",
            "d2_memory_add",
            "d2_memory_search",
            "d2_get_info",
        ],
    }


__all__ = [
    "is_d2_available",
    "d2_compile",
    "d2_memory_add",
    "d2_memory_search",
    "d2_get_info",
]

if _D2_AVAILABLE:
    _LOGGER.info("D2 adapter configured")
else:
    _LOGGER.debug("D2 adapter not configured")
