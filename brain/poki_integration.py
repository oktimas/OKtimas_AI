"""poki integration for OKTIMAS.

poki (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/JosssphZhou/poki

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('POKI_URL',)
_POKI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _POKI_ENDPOINT = _val
        break
_POKI_AVAILABLE = bool(_POKI_ENDPOINT)
_POKI_IMPORT_ERROR = None if _POKI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the poki adapter"
)


_logger = logging.getLogger("oktimas.poki")


def is_poki_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _POKI_AVAILABLE


def poki_memory_add(text: str, namespace: str = "poki") -> str:
    """Store a note in the OKTIMAS memory layer under the poki namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def poki_memory_search(query: str, namespace: str = "poki", k: int = 3) -> list:
    """Search OKTIMAS memory for poki notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def poki_get_info() -> dict:
    """Return poki integration info for discovery/registry."""
    return {
        "name": "poki",
        "repo": "https://github.com/JosssphZhou/poki",
        "license": "unverified",
        "kind": "adapter",
        "available": _POKI_AVAILABLE,
        "load_error": _POKI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_poki_available",
            "poki_memory_add",
            "poki_memory_search",
        ],
    }


__all__ = [
    "is_poki_available",
    "poki_memory_add",
    "poki_memory_search",
    "poki_get_info",
]

if _POKI_AVAILABLE:
    _logger.info("poki adapter configured")
else:
    _logger.debug("poki adapter not configured")
