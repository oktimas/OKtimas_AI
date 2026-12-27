"""KEDA integration for OKTIMAS.

KEDA (unverified) [345] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kedacore/keda

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KEDA_URL',)
_KEDA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KEDA_ENDPOINT = _val
        break
_KEDA_AVAILABLE = bool(_KEDA_ENDPOINT)
_KEDA_IMPORT_ERROR = None if _KEDA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the KEDA adapter"
)


_logger = logging.getLogger("oktimas.keda")


def is_keda_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KEDA_AVAILABLE


def keda_memory_add(text: str, namespace: str = "keda") -> str:
    """Store a note in the OKTIMAS memory layer under the KEDA namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def keda_memory_search(query: str, namespace: str = "keda", k: int = 3) -> list:
    """Search OKTIMAS memory for KEDA notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def keda_get_info() -> dict:
    """Return KEDA integration info for discovery/registry."""
    return {
        "name": "KEDA",
        "repo": "https://github.com/kedacore/keda",
        "license": "unverified",
        "kind": "adapter",
        "available": _KEDA_AVAILABLE,
        "load_error": _KEDA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_keda_available",
            "keda_memory_add",
            "keda_memory_search",
        ],
    }


__all__ = [
    "is_keda_available",
    "keda_memory_add",
    "keda_memory_search",
    "keda_get_info",
]

if _KEDA_AVAILABLE:
    _logger.info("KEDA adapter configured")
else:
    _logger.debug("KEDA adapter not configured")
