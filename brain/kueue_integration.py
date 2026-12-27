"""Kueue integration for OKTIMAS.

Kueue (unverified) [347] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kubernetes-sigs/kueue

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KUEUE_URL',)
_KUEUE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KUEUE_ENDPOINT = _val
        break
_KUEUE_AVAILABLE = bool(_KUEUE_ENDPOINT)
_KUEUE_IMPORT_ERROR = None if _KUEUE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Kueue adapter"
)


_logger = logging.getLogger("oktimas.kueue")


def is_kueue_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KUEUE_AVAILABLE


def kueue_memory_add(text: str, namespace: str = "kueue") -> str:
    """Store a note in the OKTIMAS memory layer under the Kueue namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kueue_memory_search(query: str, namespace: str = "kueue", k: int = 3) -> list:
    """Search OKTIMAS memory for Kueue notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kueue_get_info() -> dict:
    """Return Kueue integration info for discovery/registry."""
    return {
        "name": "Kueue",
        "repo": "https://github.com/kubernetes-sigs/kueue",
        "license": "unverified",
        "kind": "adapter",
        "available": _KUEUE_AVAILABLE,
        "load_error": _KUEUE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kueue_available",
            "kueue_memory_add",
            "kueue_memory_search",
        ],
    }


__all__ = [
    "is_kueue_available",
    "kueue_memory_add",
    "kueue_memory_search",
    "kueue_get_info",
]

if _KUEUE_AVAILABLE:
    _logger.info("Kueue adapter configured")
else:
    _logger.debug("Kueue adapter not configured")
