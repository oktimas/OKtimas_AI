"""PixiJS integration for OKTIMAS.

PixiJS (MIT) [81] — optional self-hosted pixijs runtime adapter bridge with OKTIMAS memory.
https://github.com/pixijs/pixijs

License: MIT (upstream) — compatible with OKTIMAS (MIT). Clean-room integration:
no upstream source is copied; OKTIMAS-native ops run over the pixijs JS runtime contract.

What OKTIMAS does with it: validate + store PixiJS game scene scripts (JS) in the OKTIMAS
memory layer (agent workflows keep game-dev artefacts).

Ops:
    pixijs_validate(source: str) -> {"ok", "valid", ...}
    pixijs_memory_add / pixijs_memory_search / pixijs_get_info / is_pixijs_available
"""

from __future__ import annotations

import json
import logging
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

_ENV_REQUIRED = ()
_PIXIJS_NODE = shutil.which("node") or ""


def _env_endpoint() -> str:
    value = ""
    for _key in _ENV_REQUIRED:
        _val = (os.getenv(_key) or "").strip()
        if _val:
            value = _val
            break
    return value


_PIXIJS_NODE = _env_endpoint() or _PIXIJS_NODE
_PIXIJS_AVAILABLE = bool(_PIXIJS_NODE)
_PIXIJS_IMPORT_ERROR = None if _PIXIJS_AVAILABLE else (
    "node runtime nahi mila (pixijs validate ke liye) — " + " or ".join(_ENV_REQUIRED) + " to enable"
)

_LOGGER = logging.getLogger("oktimas.pixijs")


def is_pixijs_available() -> bool:
    """Return True when a JS runtime (node) is available for pixijs script checks."""
    return _PIXIJS_AVAILABLE


def pixijs_memory_add(text: str, namespace: str = "pixijs") -> str:
    """Store one artefact (game scene / trace) in the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pixijs_memory_search(query: str, namespace: str = "pixijs", k: int = 3) -> list:
    """Recall stored PixiJS artefacts relevant to the query."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pixijs_validate(source: str = "") -> dict:
    """Validate a PixiJS game script (JS) via node --check. Never raises."""
    src = str(source or "").strip()
    if not src:
        return {"ok": False, "slug": "pixijs/pixijs", "error": "empty script source"}
    if not _PIXIJS_NODE:
        return {"ok": False, "slug": "pixijs/pixijs", "error": "node runtime not available",
                "available": False}
    with tempfile.TemporaryDirectory() as td:
        js = Path(td) / "scene.js"
        js.write_text(src, encoding="utf-8")
        try:
            proc = subprocess.run([_PIXIJS_NODE, "--check", str(js)], capture_output=True, text=True, timeout=30)
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "slug": "pixijs/pixijs", "error": "%s: %s" % (type(exc).__name__, exc)}
        if proc.returncode != 0:
            return {"ok": False, "slug": "pixijs/pixijs",
                    "error": "pixijs script check failed rc=%s %s" % (proc.returncode, (proc.stderr or "").strip()[:400]),
                    "returncode": proc.returncode}
        return {"ok": True, "slug": "pixijs/pixijs", "valid": True}


def pixijs_get_info() -> dict:
    """Return PixiJS integration info for discovery/registry."""
    return {
        "name": "pixijs",
        "repo": "https://github.com/pixijs/pixijs",
        "license": "MIT",
        "kind": "runtime",
        "available": _PIXIJS_AVAILABLE,
        "load_error": _PIXIJS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "node": _PIXIJS_NODE,
        "capabilities": [
            "is_pixijs_available",
            "pixijs_validate",
            "pixijs_memory_add",
            "pixijs_memory_search",
            "pixijs_get_info",
        ],
    }


__all__ = [
    "is_pixijs_available",
    "pixijs_validate",
    "pixijs_memory_add",
    "pixijs_memory_search",
    "pixijs_get_info",
]

if _PIXIJS_AVAILABLE:
    _LOGGER.info("PixiJS adapter configured")
else:
    _LOGGER.debug("PixiJS adapter not configured")
