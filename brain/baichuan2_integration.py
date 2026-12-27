"""Baichuan2 integration for OKTIMAS.

Baichuan2 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/baichuan-inc/baichuan2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BAICHUAN2_URL',)
_BAICHUAN2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BAICHUAN2_ENDPOINT = _val
        break
_BAICHUAN2_AVAILABLE = bool(_BAICHUAN2_ENDPOINT)
_BAICHUAN2_IMPORT_ERROR = None if _BAICHUAN2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Baichuan2 adapter"
)


_logger = logging.getLogger("oktimas.baichuan2")


def is_baichuan2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BAICHUAN2_AVAILABLE


def baichuan2_memory_add(text: str, namespace: str = "baichuan2") -> str:
    """Store a note in the OKTIMAS memory layer under the Baichuan2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def baichuan2_memory_search(query: str, namespace: str = "baichuan2", k: int = 3) -> list:
    """Search OKTIMAS memory for Baichuan2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def baichuan2_get_info() -> dict:
    """Return Baichuan2 integration info for discovery/registry."""
    return {
        "name": "Baichuan2",
        "repo": "https://github.com/baichuan-inc/baichuan2",
        "license": "unverified",
        "kind": "adapter",
        "available": _BAICHUAN2_AVAILABLE,
        "load_error": _BAICHUAN2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_baichuan2_available",
            "baichuan2_memory_add",
            "baichuan2_memory_search",
        ],
    }


__all__ = [
    "is_baichuan2_available",
    "baichuan2_memory_add",
    "baichuan2_memory_search",
    "baichuan2_get_info",
]

if _BAICHUAN2_AVAILABLE:
    _logger.info("Baichuan2 adapter configured")
else:
    _logger.debug("Baichuan2 adapter not configured")
