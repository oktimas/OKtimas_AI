"""ZeroSearch integration for OKTIMAS.

ZeroSearch (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alibaba-nlp/zerosearch

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ZEROSEARCH_URL',)
_ZEROSEARCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZEROSEARCH_ENDPOINT = _val
        break
_ZEROSEARCH_AVAILABLE = bool(_ZEROSEARCH_ENDPOINT)
_ZEROSEARCH_IMPORT_ERROR = None if _ZEROSEARCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ZeroSearch adapter"
)


_logger = logging.getLogger("oktimas.zerosearch")


def is_zerosearch_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZEROSEARCH_AVAILABLE


def zerosearch_memory_add(text: str, namespace: str = "zerosearch") -> str:
    """Store a note in the OKTIMAS memory layer under the ZeroSearch namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zerosearch_memory_search(query: str, namespace: str = "zerosearch", k: int = 3) -> list:
    """Search OKTIMAS memory for ZeroSearch notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zerosearch_get_info() -> dict:
    """Return ZeroSearch integration info for discovery/registry."""
    return {
        "name": "ZeroSearch",
        "repo": "https://github.com/alibaba-nlp/zerosearch",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZEROSEARCH_AVAILABLE,
        "load_error": _ZEROSEARCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zerosearch_available",
            "zerosearch_memory_add",
            "zerosearch_memory_search",
        ],
    }


__all__ = [
    "is_zerosearch_available",
    "zerosearch_memory_add",
    "zerosearch_memory_search",
    "zerosearch_get_info",
]

if _ZEROSEARCH_AVAILABLE:
    _logger.info("ZeroSearch adapter configured")
else:
    _logger.debug("ZeroSearch adapter not configured")
