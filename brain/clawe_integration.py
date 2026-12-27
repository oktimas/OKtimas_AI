"""clawe integration for OKTIMAS.

clawe (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/getclawe/clawe

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLAWE_URL',)
_CLAWE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLAWE_ENDPOINT = _val
        break
_CLAWE_AVAILABLE = bool(_CLAWE_ENDPOINT)
_CLAWE_IMPORT_ERROR = None if _CLAWE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the clawe adapter"
)


_logger = logging.getLogger("oktimas.clawe")


def is_clawe_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLAWE_AVAILABLE


def clawe_memory_add(text: str, namespace: str = "clawe") -> str:
    """Store a note in the OKTIMAS memory layer under the clawe namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def clawe_memory_search(query: str, namespace: str = "clawe", k: int = 3) -> list:
    """Search OKTIMAS memory for clawe notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def clawe_get_info() -> dict:
    """Return clawe integration info for discovery/registry."""
    return {
        "name": "clawe",
        "repo": "https://github.com/getclawe/clawe",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLAWE_AVAILABLE,
        "load_error": _CLAWE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_clawe_available",
            "clawe_memory_add",
            "clawe_memory_search",
        ],
    }


__all__ = [
    "is_clawe_available",
    "clawe_memory_add",
    "clawe_memory_search",
    "clawe_get_info",
]

if _CLAWE_AVAILABLE:
    _logger.info("clawe adapter configured")
else:
    _logger.debug("clawe adapter not configured")
