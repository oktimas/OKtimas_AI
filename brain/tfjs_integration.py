"""tfjs integration for OKTIMAS.

tfjs (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tensorflow/tfjs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TFJS_URL',)
_TFJS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TFJS_ENDPOINT = _val
        break
_TFJS_AVAILABLE = bool(_TFJS_ENDPOINT)
_TFJS_IMPORT_ERROR = None if _TFJS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tfjs adapter"
)


_logger = logging.getLogger("oktimas.tfjs")


def is_tfjs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TFJS_AVAILABLE


def tfjs_memory_add(text: str, namespace: str = "tfjs") -> str:
    """Store a note in the OKTIMAS memory layer under the tfjs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tfjs_memory_search(query: str, namespace: str = "tfjs", k: int = 3) -> list:
    """Search OKTIMAS memory for tfjs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tfjs_get_info() -> dict:
    """Return tfjs integration info for discovery/registry."""
    return {
        "name": "tfjs",
        "repo": "https://github.com/tensorflow/tfjs",
        "license": "unverified",
        "kind": "adapter",
        "available": _TFJS_AVAILABLE,
        "load_error": _TFJS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tfjs_available",
            "tfjs_memory_add",
            "tfjs_memory_search",
        ],
    }


__all__ = [
    "is_tfjs_available",
    "tfjs_memory_add",
    "tfjs_memory_search",
    "tfjs_get_info",
]

if _TFJS_AVAILABLE:
    _logger.info("tfjs adapter configured")
else:
    _logger.debug("tfjs adapter not configured")
