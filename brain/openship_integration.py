"""openship integration for OKTIMAS.

openship (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/oblien/openship

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENSHIP_URL',)
_OPENSHIP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENSHIP_ENDPOINT = _val
        break
_OPENSHIP_AVAILABLE = bool(_OPENSHIP_ENDPOINT)
_OPENSHIP_IMPORT_ERROR = None if _OPENSHIP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openship adapter"
)


_logger = logging.getLogger("oktimas.openship")


def is_openship_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENSHIP_AVAILABLE


def openship_memory_add(text: str, namespace: str = "openship") -> str:
    """Store a note in the OKTIMAS memory layer under the openship namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openship_memory_search(query: str, namespace: str = "openship", k: int = 3) -> list:
    """Search OKTIMAS memory for openship notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openship_get_info() -> dict:
    """Return openship integration info for discovery/registry."""
    return {
        "name": "openship",
        "repo": "https://github.com/oblien/openship",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENSHIP_AVAILABLE,
        "load_error": _OPENSHIP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openship_available",
            "openship_memory_add",
            "openship_memory_search",
        ],
    }


__all__ = [
    "is_openship_available",
    "openship_memory_add",
    "openship_memory_search",
    "openship_get_info",
]

if _OPENSHIP_AVAILABLE:
    _logger.info("openship adapter configured")
else:
    _logger.debug("openship adapter not configured")
