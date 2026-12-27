"""kody integration for OKTIMAS.

kody (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kody-hq/kody

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KODY_URL',)
_KODY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KODY_ENDPOINT = _val
        break
_KODY_AVAILABLE = bool(_KODY_ENDPOINT)
_KODY_IMPORT_ERROR = None if _KODY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kody adapter"
)


_logger = logging.getLogger("oktimas.kody")


def is_kody_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KODY_AVAILABLE


def kody_memory_add(text: str, namespace: str = "kody") -> str:
    """Store a note in the OKTIMAS memory layer under the kody namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kody_memory_search(query: str, namespace: str = "kody", k: int = 3) -> list:
    """Search OKTIMAS memory for kody notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kody_get_info() -> dict:
    """Return kody integration info for discovery/registry."""
    return {
        "name": "kody",
        "repo": "https://github.com/kody-hq/kody",
        "license": "unverified",
        "kind": "adapter",
        "available": _KODY_AVAILABLE,
        "load_error": _KODY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kody_available",
            "kody_memory_add",
            "kody_memory_search",
        ],
    }


__all__ = [
    "is_kody_available",
    "kody_memory_add",
    "kody_memory_search",
    "kody_get_info",
]

if _KODY_AVAILABLE:
    _logger.info("kody adapter configured")
else:
    _logger.debug("kody adapter not configured")
