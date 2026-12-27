"""SALMONN integration for OKTIMAS.

SALMONN (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bytedance/salmonn

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SALMONN_URL',)
_SALMONN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SALMONN_ENDPOINT = _val
        break
_SALMONN_AVAILABLE = bool(_SALMONN_ENDPOINT)
_SALMONN_IMPORT_ERROR = None if _SALMONN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SALMONN adapter"
)


_logger = logging.getLogger("oktimas.salmonn")


def is_salmonn_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SALMONN_AVAILABLE


def salmonn_memory_add(text: str, namespace: str = "salmonn") -> str:
    """Store a note in the OKTIMAS memory layer under the SALMONN namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def salmonn_memory_search(query: str, namespace: str = "salmonn", k: int = 3) -> list:
    """Search OKTIMAS memory for SALMONN notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def salmonn_get_info() -> dict:
    """Return SALMONN integration info for discovery/registry."""
    return {
        "name": "SALMONN",
        "repo": "https://github.com/bytedance/salmonn",
        "license": "unverified",
        "kind": "adapter",
        "available": _SALMONN_AVAILABLE,
        "load_error": _SALMONN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_salmonn_available",
            "salmonn_memory_add",
            "salmonn_memory_search",
        ],
    }


__all__ = [
    "is_salmonn_available",
    "salmonn_memory_add",
    "salmonn_memory_search",
    "salmonn_get_info",
]

if _SALMONN_AVAILABLE:
    _logger.info("SALMONN adapter configured")
else:
    _logger.debug("SALMONN adapter not configured")
