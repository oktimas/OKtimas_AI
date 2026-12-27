"""koreader/koreader integration for OKTIMAS.

koreader/koreader (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/koreader/koreader

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KOREADER_KOREADER_URL',)
_KOREADER_KOREADER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KOREADER_KOREADER_ENDPOINT = _val
        break
_KOREADER_KOREADER_AVAILABLE = bool(_KOREADER_KOREADER_ENDPOINT)
_KOREADER_KOREADER_IMPORT_ERROR = None if _KOREADER_KOREADER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the koreader/koreader adapter"
)


_logger = logging.getLogger("oktimas.koreader_koreader")


def is_koreader_koreader_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KOREADER_KOREADER_AVAILABLE


def koreader_koreader_memory_add(text: str, namespace: str = "koreader_koreader") -> str:
    """Store a note in the OKTIMAS memory layer under the koreader/koreader namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def koreader_koreader_memory_search(query: str, namespace: str = "koreader_koreader", k: int = 3) -> list:
    """Search OKTIMAS memory for koreader/koreader notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def koreader_koreader_get_info() -> dict:
    """Return koreader/koreader integration info for discovery/registry."""
    return {
        "name": "koreader/koreader",
        "repo": "https://github.com/koreader/koreader",
        "license": "unverified",
        "kind": "adapter",
        "available": _KOREADER_KOREADER_AVAILABLE,
        "load_error": _KOREADER_KOREADER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_koreader_koreader_available",
            "koreader_koreader_memory_add",
            "koreader_koreader_memory_search",
        ],
    }


__all__ = [
    "is_koreader_koreader_available",
    "koreader_koreader_memory_add",
    "koreader_koreader_memory_search",
    "koreader_koreader_get_info",
]

if _KOREADER_KOREADER_AVAILABLE:
    _logger.info("koreader/koreader adapter configured")
else:
    _logger.debug("koreader/koreader adapter not configured")
