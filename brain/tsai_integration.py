"""tsai integration for OKTIMAS.

tsai (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/timeseriesai/tsai

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TSAI_URL',)
_TSAI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TSAI_ENDPOINT = _val
        break
_TSAI_AVAILABLE = bool(_TSAI_ENDPOINT)
_TSAI_IMPORT_ERROR = None if _TSAI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tsai adapter"
)


_logger = logging.getLogger("oktimas.tsai")


def is_tsai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TSAI_AVAILABLE


def tsai_memory_add(text: str, namespace: str = "tsai") -> str:
    """Store a note in the OKTIMAS memory layer under the tsai namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tsai_memory_search(query: str, namespace: str = "tsai", k: int = 3) -> list:
    """Search OKTIMAS memory for tsai notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tsai_get_info() -> dict:
    """Return tsai integration info for discovery/registry."""
    return {
        "name": "tsai",
        "repo": "https://github.com/timeseriesai/tsai",
        "license": "unverified",
        "kind": "adapter",
        "available": _TSAI_AVAILABLE,
        "load_error": _TSAI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tsai_available",
            "tsai_memory_add",
            "tsai_memory_search",
        ],
    }


__all__ = [
    "is_tsai_available",
    "tsai_memory_add",
    "tsai_memory_search",
    "tsai_get_info",
]

if _TSAI_AVAILABLE:
    _logger.info("tsai adapter configured")
else:
    _logger.debug("tsai adapter not configured")
