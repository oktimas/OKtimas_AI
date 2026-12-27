"""github1s integration for OKTIMAS.

github1s (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/conwnet/github1s

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GITHUB1S_URL',)
_GITHUB1S_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GITHUB1S_ENDPOINT = _val
        break
_GITHUB1S_AVAILABLE = bool(_GITHUB1S_ENDPOINT)
_GITHUB1S_IMPORT_ERROR = None if _GITHUB1S_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the github1s adapter"
)


_logger = logging.getLogger("oktimas.github1s")


def is_github1s_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GITHUB1S_AVAILABLE


def github1s_memory_add(text: str, namespace: str = "github1s") -> str:
    """Store a note in the OKTIMAS memory layer under the github1s namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def github1s_memory_search(query: str, namespace: str = "github1s", k: int = 3) -> list:
    """Search OKTIMAS memory for github1s notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def github1s_get_info() -> dict:
    """Return github1s integration info for discovery/registry."""
    return {
        "name": "github1s",
        "repo": "https://github.com/conwnet/github1s",
        "license": "unverified",
        "kind": "adapter",
        "available": _GITHUB1S_AVAILABLE,
        "load_error": _GITHUB1S_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_github1s_available",
            "github1s_memory_add",
            "github1s_memory_search",
        ],
    }


__all__ = [
    "is_github1s_available",
    "github1s_memory_add",
    "github1s_memory_search",
    "github1s_get_info",
]

if _GITHUB1S_AVAILABLE:
    _logger.info("github1s adapter configured")
else:
    _logger.debug("github1s adapter not configured")
