"""PlayCanvas Engine integration for OKTIMAS.

PlayCanvas Engine (MIT) [84] — optional self-hosted playcanvas runtime adapter bridge with OKTIMAS memory.
https://github.com/playcanvas/engine

License: MIT (upstream) — compatible with OKTIMAS (MIT). Clean-room integration:
no upstream source is copied; OKTIMAS-native ops run over the playcanvas JS runtime contract.

What OKTIMAS does with it: validate + store Playcanvas game scripts (JS) in the OKTIMAS
memory layer (agent workflows keep game-dev artefacts).

Ops:
    playcanvas_validate(source: str) -> {"ok", "valid", ...}
    playcanvas_memory_add / playcanvas_memory_search / playcanvas_get_info / is_playcanvas_available
"""

from __future__ import annotations

import logging
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

_ENV_REQUIRED = ()
_PLAYCANVAS_NODE = shutil.which("node") or ""


def _env_endpoint() -> str:
    value = ""
    for _key in _ENV_REQUIRED:
        _val = (os.getenv(_key) or "").strip()
        if _val:
            value = _val
            break
    return value


_PLAYCANVAS_NODE = _env_endpoint() or _PLAYCANVAS_NODE
_PLAYCANVAS_AVAILABLE = bool(_PLAYCANVAS_NODE)
_PLAYCANVAS_IMPORT_ERROR = None if _PLAYCANVAS_AVAILABLE else (
    "node runtime nahi mila (playcanvas validate ke liye) — " + " or ".join(_ENV_REQUIRED) + " to enable"
)

_LOGGER = logging.getLogger("oktimas.playcanvas")


def is_playcanvas_available() -> bool:
    """Return True when a JS runtime (node) is available for playcanvas script checks."""
    return _PLAYCANVAS_AVAILABLE


def playcanvas_memory_add(text: str, namespace: str = "playcanvas") -> str:
    """Store one artefact (game scene / trace) in the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def playcanvas_memory_search(query: str, namespace: str = "playcanvas", k: int = 3) -> list:
    """Recall stored PlayCanvas artefacts relevant to the query."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def playcanvas_validate(source: str = "") -> dict:
    """Validate a PlayCanvas game script (JS) via node --check. Never raises."""
    src = str(source or "").strip()
    if not src:
        return {"ok": False, "slug": "playcanvas/engine", "error": "empty script source"}
    if not _PLAYCANVAS_NODE:
        return {"ok": False, "slug": "playcanvas/engine", "error": "node runtime not available",
                "available": False}
    with tempfile.TemporaryDirectory() as td:
        js = Path(td) / "scene.js"
        js.write_text(src, encoding="utf-8")
        try:
            proc = subprocess.run([_PLAYCANVAS_NODE, "--check", str(js)], capture_output=True, text=True, timeout=30)
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "slug": "playcanvas/engine", "error": "%s: %s" % (type(exc).__name__, exc)}
        if proc.returncode != 0:
            return {"ok": False, "slug": "playcanvas/engine",
                    "error": "playcanvas script check failed rc=%s %s" % (proc.returncode, (proc.stderr or "").strip()[:400]),
                    "returncode": proc.returncode}
        return {"ok": True, "slug": "playcanvas/engine", "valid": True}


def playcanvas_get_info() -> dict:
    """Return PlayCanvas Engine integration info for discovery/registry."""
    return {
        "name": "playcanvas",
        "repo": "https://github.com/playcanvas/engine",
        "license": "MIT",
        "kind": "runtime",
        "available": _PLAYCANVAS_AVAILABLE,
        "load_error": _PLAYCANVAS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "node": _PLAYCANVAS_NODE,
        "capabilities": [
            "is_playcanvas_available",
            "playcanvas_validate",
            "playcanvas_memory_add",
            "playcanvas_memory_search",
            "playcanvas_get_info",
        ],
    }


__all__ = [
    "is_playcanvas_available",
    "playcanvas_validate",
    "playcanvas_memory_add",
    "playcanvas_memory_search",
    "playcanvas_get_info",
]

if _PLAYCANVAS_AVAILABLE:
    _LOGGER.info("PlayCanvas adapter configured")
else:
    _LOGGER.debug("PlayCanvas adapter not configured")
