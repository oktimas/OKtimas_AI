"""kyverno integration for OKTIMAS.

kyverno (unverified) [1577] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kyverno/kyverno

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_KYVERNO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KYVERNO_ENDPOINT = _val
        break
_KYVERNO_AVAILABLE = bool(_KYVERNO_ENDPOINT)
_KYVERNO_IMPORT_ERROR = None if _KYVERNO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kyverno adapter"
)


_logger = logging.getLogger("oktimas.kyverno")


def is_kyverno_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KYVERNO_AVAILABLE


def kyverno_memory_add(text: str, namespace: str = "kyverno") -> str:
    """Store a note in the OKTIMAS memory layer under the kyverno namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kyverno_memory_search(query: str, namespace: str = "kyverno", k: int = 3) -> list:
    """Search OKTIMAS memory for kyverno notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kyverno_get_info() -> dict:
    """Return kyverno integration info for discovery/registry."""
    return {
        "name": "kyverno",
        "repo": "https://github.com/kyverno/kyverno",
        "license": "unverified",
        "kind": "adapter",
        "available": _KYVERNO_AVAILABLE,
        "load_error": _KYVERNO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kyverno_available",
            "kyverno_memory_add",
            "kyverno_memory_search",
        ],
    }


__all__ = [
    "is_kyverno_available",
    "kyverno_memory_add",
    "kyverno_memory_search",
    "kyverno_get_info",
]

if _KYVERNO_AVAILABLE:
    _logger.info("kyverno adapter configured")
else:
    _logger.debug("kyverno adapter not configured")
