"""gastown integration for OKTIMAS.

gastown (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gastownhall/gastown

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GASTOWN_URL',)
_GASTOWN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GASTOWN_ENDPOINT = _val
        break
_GASTOWN_AVAILABLE = bool(_GASTOWN_ENDPOINT)
_GASTOWN_IMPORT_ERROR = None if _GASTOWN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gastown adapter"
)


_logger = logging.getLogger("oktimas.gastown")


def is_gastown_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GASTOWN_AVAILABLE


def gastown_memory_add(text: str, namespace: str = "gastown") -> str:
    """Store a note in the OKTIMAS memory layer under the gastown namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gastown_memory_search(query: str, namespace: str = "gastown", k: int = 3) -> list:
    """Search OKTIMAS memory for gastown notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gastown_get_info() -> dict:
    """Return gastown integration info for discovery/registry."""
    return {
        "name": "gastown",
        "repo": "https://github.com/gastownhall/gastown",
        "license": "unverified",
        "kind": "adapter",
        "available": _GASTOWN_AVAILABLE,
        "load_error": _GASTOWN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gastown_available",
            "gastown_memory_add",
            "gastown_memory_search",
        ],
    }


__all__ = [
    "is_gastown_available",
    "gastown_memory_add",
    "gastown_memory_search",
    "gastown_get_info",
]

if _GASTOWN_AVAILABLE:
    _logger.info("gastown adapter configured")
else:
    _logger.debug("gastown adapter not configured")
