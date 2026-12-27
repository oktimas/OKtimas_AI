"""smartrecruiter integration for OKTIMAS.

smartrecruiter (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/anigenai/smartrecruiter

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SMARTRECRUITER_URL',)
_SMARTRECRUITER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SMARTRECRUITER_ENDPOINT = _val
        break
_SMARTRECRUITER_AVAILABLE = bool(_SMARTRECRUITER_ENDPOINT)
_SMARTRECRUITER_IMPORT_ERROR = None if _SMARTRECRUITER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the smartrecruiter adapter"
)


_logger = logging.getLogger("oktimas.smartrecruiter")


def is_smartrecruiter_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SMARTRECRUITER_AVAILABLE


def smartrecruiter_memory_add(text: str, namespace: str = "smartrecruiter") -> str:
    """Store a note in the OKTIMAS memory layer under the smartrecruiter namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def smartrecruiter_memory_search(query: str, namespace: str = "smartrecruiter", k: int = 3) -> list:
    """Search OKTIMAS memory for smartrecruiter notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def smartrecruiter_get_info() -> dict:
    """Return smartrecruiter integration info for discovery/registry."""
    return {
        "name": "smartrecruiter",
        "repo": "https://github.com/anigenai/smartrecruiter",
        "license": "unverified",
        "kind": "adapter",
        "available": _SMARTRECRUITER_AVAILABLE,
        "load_error": _SMARTRECRUITER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_smartrecruiter_available",
            "smartrecruiter_memory_add",
            "smartrecruiter_memory_search",
        ],
    }


__all__ = [
    "is_smartrecruiter_available",
    "smartrecruiter_memory_add",
    "smartrecruiter_memory_search",
    "smartrecruiter_get_info",
]

if _SMARTRECRUITER_AVAILABLE:
    _logger.info("smartrecruiter adapter configured")
else:
    _logger.debug("smartrecruiter adapter not configured")
