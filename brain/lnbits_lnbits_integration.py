"""lnbits/lnbits integration for OKTIMAS.

lnbits/lnbits (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lnbits/lnbits

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LNBITS_LNBITS_URL',)
_LNBITS_LNBITS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LNBITS_LNBITS_ENDPOINT = _val
        break
_LNBITS_LNBITS_AVAILABLE = bool(_LNBITS_LNBITS_ENDPOINT)
_LNBITS_LNBITS_IMPORT_ERROR = None if _LNBITS_LNBITS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the lnbits/lnbits adapter"
)


_logger = logging.getLogger("oktimas.lnbits_lnbits")


def is_lnbits_lnbits_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LNBITS_LNBITS_AVAILABLE


def lnbits_lnbits_memory_add(text: str, namespace: str = "lnbits_lnbits") -> str:
    """Store a note in the OKTIMAS memory layer under the lnbits/lnbits namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lnbits_lnbits_memory_search(query: str, namespace: str = "lnbits_lnbits", k: int = 3) -> list:
    """Search OKTIMAS memory for lnbits/lnbits notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lnbits_lnbits_get_info() -> dict:
    """Return lnbits/lnbits integration info for discovery/registry."""
    return {
        "name": "lnbits/lnbits",
        "repo": "https://github.com/lnbits/lnbits",
        "license": "unverified",
        "kind": "adapter",
        "available": _LNBITS_LNBITS_AVAILABLE,
        "load_error": _LNBITS_LNBITS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lnbits_lnbits_available",
            "lnbits_lnbits_memory_add",
            "lnbits_lnbits_memory_search",
        ],
    }


__all__ = [
    "is_lnbits_lnbits_available",
    "lnbits_lnbits_memory_add",
    "lnbits_lnbits_memory_search",
    "lnbits_lnbits_get_info",
]

if _LNBITS_LNBITS_AVAILABLE:
    _logger.info("lnbits/lnbits adapter configured")
else:
    _logger.debug("lnbits/lnbits adapter not configured")
