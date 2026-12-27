"""openrig integration for OKTIMAS.

openrig (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mvschwarz/openrig

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENRIG_URL',)
_OPENRIG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENRIG_ENDPOINT = _val
        break
_OPENRIG_AVAILABLE = bool(_OPENRIG_ENDPOINT)
_OPENRIG_IMPORT_ERROR = None if _OPENRIG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openrig adapter"
)


_logger = logging.getLogger("oktimas.openrig")


def is_openrig_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENRIG_AVAILABLE


def openrig_memory_add(text: str, namespace: str = "openrig") -> str:
    """Store a note in the OKTIMAS memory layer under the openrig namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openrig_memory_search(query: str, namespace: str = "openrig", k: int = 3) -> list:
    """Search OKTIMAS memory for openrig notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openrig_get_info() -> dict:
    """Return openrig integration info for discovery/registry."""
    return {
        "name": "openrig",
        "repo": "https://github.com/mvschwarz/openrig",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENRIG_AVAILABLE,
        "load_error": _OPENRIG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openrig_available",
            "openrig_memory_add",
            "openrig_memory_search",
        ],
    }


__all__ = [
    "is_openrig_available",
    "openrig_memory_add",
    "openrig_memory_search",
    "openrig_get_info",
]

if _OPENRIG_AVAILABLE:
    _logger.info("openrig adapter configured")
else:
    _logger.debug("openrig adapter not configured")
