"""IncarnaMind integration for OKTIMAS.

IncarnaMind (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/IncarnaMind/IncarnaMind

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('INCARNAMIND_URL',)
_INCARNAMIND_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INCARNAMIND_ENDPOINT = _val
        break
_INCARNAMIND_AVAILABLE = bool(_INCARNAMIND_ENDPOINT)
_INCARNAMIND_IMPORT_ERROR = None if _INCARNAMIND_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the IncarnaMind adapter"
)


_logger = logging.getLogger("oktimas.incarnamind")


def is_incarnamind_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INCARNAMIND_AVAILABLE


def incarnamind_memory_add(text: str, namespace: str = "incarnamind") -> str:
    """Store a note in the OKTIMAS memory layer under the IncarnaMind namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def incarnamind_memory_search(query: str, namespace: str = "incarnamind", k: int = 3) -> list:
    """Search OKTIMAS memory for IncarnaMind notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def incarnamind_get_info() -> dict:
    """Return IncarnaMind integration info for discovery/registry."""
    return {
        "name": "IncarnaMind",
        "repo": "https://github.com/IncarnaMind/IncarnaMind",
        "license": "unverified",
        "kind": "adapter",
        "available": _INCARNAMIND_AVAILABLE,
        "load_error": _INCARNAMIND_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_incarnamind_available",
            "incarnamind_memory_add",
            "incarnamind_memory_search",
        ],
    }


__all__ = [
    "is_incarnamind_available",
    "incarnamind_memory_add",
    "incarnamind_memory_search",
    "incarnamind_get_info",
]

if _INCARNAMIND_AVAILABLE:
    _logger.info("IncarnaMind adapter configured")
else:
    _logger.debug("IncarnaMind adapter not configured")
