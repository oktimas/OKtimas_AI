"""Babylon.js integration for OKTIMAS.

Babylon.js (MIT) [83] — optional self-hosted babylonjs runtime adapter bridge with OKTIMAS memory.
https://github.com/BabylonJS/Babylon.js

License: MIT (upstream) — compatible with OKTIMAS (MIT). Clean-room integration:
no upstream source is copied; OKTIMAS-native ops run over the babylonjs JS runtime contract.

What OKTIMAS does with it: validate + store Babylon.js game scripts (JS) in the OKTIMAS
memory layer (agent workflows keep game-dev artefacts).

Ops:
    babylon_validate(source: str) -> {"ok", "valid", ...}
    babylon_memory_add / babylon_memory_search / babylon_get_info / is_babylon_available
"""

from __future__ import annotations

import logging
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

_ENV_REQUIRED = ()
_BABYLON_JS_NODE = shutil.which("node") or ""


def _env_endpoint() -> str:
    value = ""
    for _key in _ENV_REQUIRED:
        _val = (os.getenv(_key) or "").strip()
        if _val:
            value = _val
            break
    return value


_BABYLON_JS_NODE = _env_endpoint() or _BABYLON_JS_NODE
_BABYLON_JS_AVAILABLE = bool(_BABYLON_JS_NODE)
_BABYLON_JS_IMPORT_ERROR = None if _BABYLON_JS_AVAILABLE else (
    "node runtime nahi mila (babylon validate ke liye) — " + " or ".join(_ENV_REQUIRED) + " to enable"
)

_LOGGER = logging.getLogger("oktimas.babylon_js")


def is_babylon_available() -> bool:
    """Return True when a JS runtime (node) is available for babylon script checks."""
    return _BABYLON_JS_AVAILABLE


def babylon_memory_add(text: str, namespace: str = "babylon_js") -> str:
    """Store one artefact (game scene / trace) in the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def babylon_memory_search(query: str, namespace: str = "babylon_js", k: int = 3) -> list:
    """Recall stored Babylon.js artefacts relevant to the query."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def babylon_validate(source: str = "") -> dict:
    """Validate a Babylon.js game script (JS) via node --check. Never raises."""
    src = str(source or "").strip()
    if not src:
        return {"ok": False, "slug": "babylonjs/babylon", "error": "empty script source"}
    if not _BABYLON_JS_NODE:
        return {"ok": False, "slug": "babylonjs/babylon", "error": "node runtime not available",
                "available": False}
    with tempfile.TemporaryDirectory() as td:
        js = Path(td) / "scene.js"
        js.write_text(src, encoding="utf-8")
        try:
            proc = subprocess.run([_BABYLON_JS_NODE, "--check", str(js)], capture_output=True, text=True, timeout=30)
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "slug": "babylonjs/babylon", "error": "%s: %s" % (type(exc).__name__, exc)}
        if proc.returncode != 0:
            return {"ok": False, "slug": "babylonjs/babylon",
                    "error": "babylon script check failed rc=%s %s" % (proc.returncode, (proc.stderr or "").strip()[:400]),
                    "returncode": proc.returncode}
        return {"ok": True, "slug": "babylonjs/babylon", "valid": True}


def babylon_get_info() -> dict:
    """Return Babylon.js integration info for discovery/registry."""
    return {
        "name": "babylon_js",
        "repo": "https://github.com/BabylonJS/Babylon.js",
        "license": "MIT",
        "kind": "runtime",
        "available": _BABYLON_JS_AVAILABLE,
        "load_error": _BABYLON_JS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "node": _BABYLON_JS_NODE,
        "capabilities": [
            "is_babylon_available",
            "babylon_validate",
            "babylon_memory_add",
            "babylon_memory_search",
            "babylon_get_info",
        ],
    }


__all__ = [
    "is_babylon_available",
    "babylon_validate",
    "babylon_memory_add",
    "babylon_memory_search",
    "babylon_get_info",
]

if _BABYLON_JS_AVAILABLE:
    _LOGGER.info("Babylon.js adapter configured")
else:
    _LOGGER.debug("Babylon.js adapter not configured")
