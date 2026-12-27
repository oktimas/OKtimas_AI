"""Perseus integration for OKTIMAS.

Perseus (unverified) [1044] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Khan/perseus

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_PERSEUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PERSEUS_ENDPOINT = _val
        break
_PERSEUS_AVAILABLE = bool(_PERSEUS_ENDPOINT)
_PERSEUS_IMPORT_ERROR = None if _PERSEUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Perseus adapter"
)


_logger = logging.getLogger("oktimas.perseus")


def is_perseus_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PERSEUS_AVAILABLE


def perseus_memory_add(text: str, namespace: str = "perseus") -> str:
    """Store a note in the OKTIMAS memory layer under the Perseus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def perseus_memory_search(query: str, namespace: str = "perseus", k: int = 3) -> list:
    """Search OKTIMAS memory for Perseus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def perseus_get_info() -> dict:
    """Return Perseus integration info for discovery/registry."""
    return {
        "name": "Perseus",
        "repo": "https://github.com/Khan/perseus",
        "license": "unverified",
        "kind": "adapter",
        "available": _PERSEUS_AVAILABLE,
        "load_error": _PERSEUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_perseus_available",
            "perseus_memory_add",
            "perseus_memory_search",
        ],
    }


__all__ = [
    "is_perseus_available",
    "perseus_memory_add",
    "perseus_memory_search",
    "perseus_get_info",
]

if _PERSEUS_AVAILABLE:
    _logger.info("Perseus adapter configured")
else:
    _logger.debug("Perseus adapter not configured")
