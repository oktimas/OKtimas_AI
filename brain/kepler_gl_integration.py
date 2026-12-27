"""kepler.gl integration for OKTIMAS.

kepler.gl (unverified) [788] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/keplergl/kepler.gl

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_KEPLER_GL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KEPLER_GL_ENDPOINT = _val
        break
_KEPLER_GL_AVAILABLE = bool(_KEPLER_GL_ENDPOINT)
_KEPLER_GL_IMPORT_ERROR = None if _KEPLER_GL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kepler.gl adapter"
)


_logger = logging.getLogger("oktimas.kepler_gl")


def is_kepler_gl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KEPLER_GL_AVAILABLE


def kepler_gl_memory_add(text: str, namespace: str = "kepler_gl") -> str:
    """Store a note in the OKTIMAS memory layer under the kepler.gl namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kepler_gl_memory_search(query: str, namespace: str = "kepler_gl", k: int = 3) -> list:
    """Search OKTIMAS memory for kepler.gl notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kepler_gl_get_info() -> dict:
    """Return kepler.gl integration info for discovery/registry."""
    return {
        "name": "kepler.gl",
        "repo": "https://github.com/keplergl/kepler.gl",
        "license": "unverified",
        "kind": "adapter",
        "available": _KEPLER_GL_AVAILABLE,
        "load_error": _KEPLER_GL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kepler_gl_available",
            "kepler_gl_memory_add",
            "kepler_gl_memory_search",
        ],
    }


__all__ = [
    "is_kepler_gl_available",
    "kepler_gl_memory_add",
    "kepler_gl_memory_search",
    "kepler_gl_get_info",
]

if _KEPLER_GL_AVAILABLE:
    _logger.info("kepler.gl adapter configured")
else:
    _logger.debug("kepler.gl adapter not configured")
