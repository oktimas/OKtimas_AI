"""Autoformer integration for OKTIMAS.

Autoformer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/thuml/autoformer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUTOFORMER_URL',)
_AUTOFORMER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTOFORMER_ENDPOINT = _val
        break
_AUTOFORMER_AVAILABLE = bool(_AUTOFORMER_ENDPOINT)
_AUTOFORMER_IMPORT_ERROR = None if _AUTOFORMER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Autoformer adapter"
)


_logger = logging.getLogger("oktimas.autoformer")


def is_autoformer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTOFORMER_AVAILABLE


def autoformer_memory_add(text: str, namespace: str = "autoformer") -> str:
    """Store a note in the OKTIMAS memory layer under the Autoformer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def autoformer_memory_search(query: str, namespace: str = "autoformer", k: int = 3) -> list:
    """Search OKTIMAS memory for Autoformer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def autoformer_get_info() -> dict:
    """Return Autoformer integration info for discovery/registry."""
    return {
        "name": "Autoformer",
        "repo": "https://github.com/thuml/autoformer",
        "license": "unverified",
        "kind": "adapter",
        "available": _AUTOFORMER_AVAILABLE,
        "load_error": _AUTOFORMER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_autoformer_available",
            "autoformer_memory_add",
            "autoformer_memory_search",
        ],
    }


__all__ = [
    "is_autoformer_available",
    "autoformer_memory_add",
    "autoformer_memory_search",
    "autoformer_get_info",
]

if _AUTOFORMER_AVAILABLE:
    _logger.info("Autoformer adapter configured")
else:
    _logger.debug("Autoformer adapter not configured")
