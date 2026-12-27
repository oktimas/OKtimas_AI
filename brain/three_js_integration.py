"""Three.js integration for OKTIMAS.

Three.js (MIT) [82] — optional self-hosted three.js runtime adapter bridge with OKTIMAS memory.
https://github.com/mrdoob/three.js

License: MIT (upstream) — compatible with OKTIMAS (MIT). Clean-room integration:
no upstream source is copied; OKTIMAS-native ops run over the three.js JS runtime contract.

What OKTIMAS does with it: validate + store Three.js game/rendering scripts (JS) in the OKTIMAS
memory layer (agent workflows keep game-dev artefacts).

Ops:
    three_validate(source: str) -> {"ok", "valid", ...}
    three_memory_add / three_memory_search / three_get_info / is_three_available
"""

from __future__ import annotations

import logging
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

_ENV_REQUIRED = ()
_THREE_JS_NODE = shutil.which("node") or ""


def _env_endpoint() -> str:
    value = ""
    for _key in _ENV_REQUIRED:
        _val = (os.getenv(_key) or "").strip()
        if _val:
            value = _val
            break
    return value


_THREE_JS_NODE = _env_endpoint() or _THREE_JS_NODE
_THREE_JS_AVAILABLE = bool(_THREE_JS_NODE)
_THREE_JS_IMPORT_ERROR = None if _THREE_JS_AVAILABLE else (
    "node runtime nahi mila (three validate ke liye) — " + " or ".join(_ENV_REQUIRED) + " to enable"
)

_LOGGER = logging.getLogger("oktimas.three_js")


def is_three_available() -> bool:
    """Return True when a JS runtime (node) is available for three.js script checks."""
    return _THREE_JS_AVAILABLE


def three_memory_add(text: str, namespace: str = "three_js") -> str:
    """Store one artefact (game scene / trace) in the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def three_memory_search(query: str, namespace: str = "three_js", k: int = 3) -> list:
    """Recall stored Three.js artefacts relevant to the query."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def three_validate(source: str = "") -> dict:
    """Validate a Three.js game script (JS) via node --check. Never raises."""
    src = str(source or "").strip()
    if not src:
        return {"ok": False, "slug": "threejs/three", "error": "empty script source"}
    if not _THREE_JS_NODE:
        return {"ok": False, "slug": "threejs/three", "error": "node runtime not available",
                "available": False}
    with tempfile.TemporaryDirectory() as td:
        js = Path(td) / "scene.js"
        js.write_text(src, encoding="utf-8")
        try:
            proc = subprocess.run([_THREE_JS_NODE, "--check", str(js)], capture_output=True, text=True, timeout=30)
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "slug": "threejs/three", "error": "%s: %s" % (type(exc).__name__, exc)}
        if proc.returncode != 0:
            return {"ok": False, "slug": "threejs/three",
                    "error": "three script check failed rc=%s %s" % (proc.returncode, (proc.stderr or "").strip()[:400]),
                    "returncode": proc.returncode}
        return {"ok": True, "slug": "threejs/three", "valid": True}


def three_get_info() -> dict:
    """Return Three.js integration info for discovery/registry."""
    return {
        "name": "three_js",
        "repo": "https://github.com/mrdoob/three.js",
        "license": "MIT",
        "kind": "runtime",
        "available": _THREE_JS_AVAILABLE,
        "load_error": _THREE_JS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "node": _THREE_JS_NODE,
        "capabilities": [
            "is_three_available",
            "three_validate",
            "three_memory_add",
            "three_memory_search",
            "three_get_info",
        ],
    }


__all__ = [
    "is_three_available",
    "three_validate",
    "three_memory_add",
    "three_memory_search",
    "three_get_info",
]

if _THREE_JS_AVAILABLE:
    _LOGGER.info("Three.js adapter configured")
else:
    _LOGGER.debug("Three.js adapter not configured")
