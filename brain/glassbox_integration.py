"""GlassBox integration for OKTIMAS.

GlassBox (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mohammedakbaransari/glassbox-agentic-governance

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GLASSBOX_URL',)
_GLASSBOX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GLASSBOX_ENDPOINT = _val
        break
_GLASSBOX_AVAILABLE = bool(_GLASSBOX_ENDPOINT)
_GLASSBOX_IMPORT_ERROR = None if _GLASSBOX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GlassBox adapter"
)


_logger = logging.getLogger("oktimas.glassbox")


def is_glassbox_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GLASSBOX_AVAILABLE


def glassbox_memory_add(text: str, namespace: str = "glassbox") -> str:
    """Store a note in the OKTIMAS memory layer under the GlassBox namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def glassbox_memory_search(query: str, namespace: str = "glassbox", k: int = 3) -> list:
    """Search OKTIMAS memory for GlassBox notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def glassbox_get_info() -> dict:
    """Return GlassBox integration info for discovery/registry."""
    return {
        "name": "GlassBox",
        "repo": "https://github.com/mohammedakbaransari/glassbox-agentic-governance",
        "license": "unverified",
        "kind": "adapter",
        "available": _GLASSBOX_AVAILABLE,
        "load_error": _GLASSBOX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_glassbox_available",
            "glassbox_memory_add",
            "glassbox_memory_search",
        ],
    }


__all__ = [
    "is_glassbox_available",
    "glassbox_memory_add",
    "glassbox_memory_search",
    "glassbox_get_info",
]

if _GLASSBOX_AVAILABLE:
    _logger.info("GlassBox adapter configured")
else:
    _logger.debug("GlassBox adapter not configured")
