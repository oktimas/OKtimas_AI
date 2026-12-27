"""tambo integration for OKTIMAS.

tambo (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tambo-ai/tambo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TAMBO_URL',)
_TAMBO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TAMBO_ENDPOINT = _val
        break
_TAMBO_AVAILABLE = bool(_TAMBO_ENDPOINT)
_TAMBO_IMPORT_ERROR = None if _TAMBO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tambo adapter"
)


_logger = logging.getLogger("oktimas.tambo")


def is_tambo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TAMBO_AVAILABLE


def tambo_memory_add(text: str, namespace: str = "tambo") -> str:
    """Store a note in the OKTIMAS memory layer under the tambo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tambo_memory_search(query: str, namespace: str = "tambo", k: int = 3) -> list:
    """Search OKTIMAS memory for tambo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tambo_get_info() -> dict:
    """Return tambo integration info for discovery/registry."""
    return {
        "name": "tambo",
        "repo": "https://github.com/tambo-ai/tambo",
        "license": "unverified",
        "kind": "adapter",
        "available": _TAMBO_AVAILABLE,
        "load_error": _TAMBO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tambo_available",
            "tambo_memory_add",
            "tambo_memory_search",
        ],
    }


__all__ = [
    "is_tambo_available",
    "tambo_memory_add",
    "tambo_memory_search",
    "tambo_get_info",
]

if _TAMBO_AVAILABLE:
    _logger.info("tambo adapter configured")
else:
    _logger.debug("tambo adapter not configured")
