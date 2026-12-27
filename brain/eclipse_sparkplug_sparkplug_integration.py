"""eclipse-sparkplug/sparkplug integration for OKTIMAS.

eclipse-sparkplug/sparkplug (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/eclipse-sparkplug/sparkplug

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ECLIPSE_SPARKPLUG_SPARKPLUG_URL',)
_ECLIPSE_SPARKPLUG_SPARKPLUG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ECLIPSE_SPARKPLUG_SPARKPLUG_ENDPOINT = _val
        break
_ECLIPSE_SPARKPLUG_SPARKPLUG_AVAILABLE = bool(_ECLIPSE_SPARKPLUG_SPARKPLUG_ENDPOINT)
_ECLIPSE_SPARKPLUG_SPARKPLUG_IMPORT_ERROR = None if _ECLIPSE_SPARKPLUG_SPARKPLUG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the eclipse-sparkplug/sparkplug adapter"
)


_logger = logging.getLogger("oktimas.eclipse_sparkplug_sparkplug")


def is_eclipse_sparkplug_sparkplug_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ECLIPSE_SPARKPLUG_SPARKPLUG_AVAILABLE


def eclipse_sparkplug_sparkplug_memory_add(text: str, namespace: str = "eclipse_sparkplug_sparkplug") -> str:
    """Store a note in the OKTIMAS memory layer under the eclipse-sparkplug/sparkplug namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def eclipse_sparkplug_sparkplug_memory_search(query: str, namespace: str = "eclipse_sparkplug_sparkplug", k: int = 3) -> list:
    """Search OKTIMAS memory for eclipse-sparkplug/sparkplug notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def eclipse_sparkplug_sparkplug_get_info() -> dict:
    """Return eclipse-sparkplug/sparkplug integration info for discovery/registry."""
    return {
        "name": "eclipse-sparkplug/sparkplug",
        "repo": "https://github.com/eclipse-sparkplug/sparkplug",
        "license": "unverified",
        "kind": "adapter",
        "available": _ECLIPSE_SPARKPLUG_SPARKPLUG_AVAILABLE,
        "load_error": _ECLIPSE_SPARKPLUG_SPARKPLUG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_eclipse_sparkplug_sparkplug_available",
            "eclipse_sparkplug_sparkplug_memory_add",
            "eclipse_sparkplug_sparkplug_memory_search",
        ],
    }


__all__ = [
    "is_eclipse_sparkplug_sparkplug_available",
    "eclipse_sparkplug_sparkplug_memory_add",
    "eclipse_sparkplug_sparkplug_memory_search",
    "eclipse_sparkplug_sparkplug_get_info",
]

if _ECLIPSE_SPARKPLUG_SPARKPLUG_AVAILABLE:
    _logger.info("eclipse-sparkplug/sparkplug adapter configured")
else:
    _logger.debug("eclipse-sparkplug/sparkplug adapter not configured")
