"""ASAP integration for OKTIMAS.

ASAP (unverified) [543] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/LeCAR-Lab/ASAP

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ASAP_URL',)
_ASAP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ASAP_ENDPOINT = _val
        break
_ASAP_AVAILABLE = bool(_ASAP_ENDPOINT)
_ASAP_IMPORT_ERROR = None if _ASAP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ASAP adapter"
)


_logger = logging.getLogger("oktimas.asap")


def is_asap_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ASAP_AVAILABLE


def asap_memory_add(text: str, namespace: str = "asap") -> str:
    """Store a note in the OKTIMAS memory layer under the ASAP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def asap_memory_search(query: str, namespace: str = "asap", k: int = 3) -> list:
    """Search OKTIMAS memory for ASAP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def asap_get_info() -> dict:
    """Return ASAP integration info for discovery/registry."""
    return {
        "name": "ASAP",
        "repo": "https://github.com/LeCAR-Lab/ASAP",
        "license": "unverified",
        "kind": "adapter",
        "available": _ASAP_AVAILABLE,
        "load_error": _ASAP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_asap_available",
            "asap_memory_add",
            "asap_memory_search",
        ],
    }


__all__ = [
    "is_asap_available",
    "asap_memory_add",
    "asap_memory_search",
    "asap_get_info",
]

if _ASAP_AVAILABLE:
    _logger.info("ASAP adapter configured")
else:
    _logger.debug("ASAP adapter not configured")
