"""B integration for OKTIMAS.

B (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ahmadhassan-bted/b

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('B_URL',)
_B_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _B_ENDPOINT = _val
        break
_B_AVAILABLE = bool(_B_ENDPOINT)
_B_IMPORT_ERROR = None if _B_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the B adapter"
)


_logger = logging.getLogger("oktimas.b")


def is_b_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _B_AVAILABLE


def b_memory_add(text: str, namespace: str = "b") -> str:
    """Store a note in the OKTIMAS memory layer under the B namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def b_memory_search(query: str, namespace: str = "b", k: int = 3) -> list:
    """Search OKTIMAS memory for B notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def b_get_info() -> dict:
    """Return B integration info for discovery/registry."""
    return {
        "name": "B",
        "repo": "https://github.com/ahmadhassan-bted/b",
        "license": "unverified",
        "kind": "adapter",
        "available": _B_AVAILABLE,
        "load_error": _B_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_b_available",
            "b_memory_add",
            "b_memory_search",
        ],
    }


__all__ = [
    "is_b_available",
    "b_memory_add",
    "b_memory_search",
    "b_get_info",
]

if _B_AVAILABLE:
    _logger.info("B adapter configured")
else:
    _logger.debug("B adapter not configured")
