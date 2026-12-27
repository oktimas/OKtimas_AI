"""Hivemind integration for OKTIMAS.

Hivemind (MIT) [399] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/learning-at-home/hivemind

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HIVEMIND_URL',)
_HIVEMIND_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HIVEMIND_ENDPOINT = _val
        break
_HIVEMIND_AVAILABLE = bool(_HIVEMIND_ENDPOINT)
_HIVEMIND_IMPORT_ERROR = None if _HIVEMIND_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Hivemind adapter"
)


_logger = logging.getLogger("oktimas.hivemind")


def is_hivemind_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HIVEMIND_AVAILABLE


def hivemind_memory_add(text: str, namespace: str = "hivemind") -> str:
    """Store a note in the OKTIMAS memory layer under the Hivemind namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hivemind_memory_search(query: str, namespace: str = "hivemind", k: int = 3) -> list:
    """Search OKTIMAS memory for Hivemind notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hivemind_get_info() -> dict:
    """Return Hivemind integration info for discovery/registry."""
    return {
        "name": "Hivemind",
        "repo": "https://github.com/learning-at-home/hivemind",
        "license": "MIT",
        "kind": "adapter",
        "available": _HIVEMIND_AVAILABLE,
        "load_error": _HIVEMIND_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hivemind_available",
            "hivemind_memory_add",
            "hivemind_memory_search",
        ],
    }


__all__ = [
    "is_hivemind_available",
    "hivemind_memory_add",
    "hivemind_memory_search",
    "hivemind_get_info",
]

if _HIVEMIND_AVAILABLE:
    _logger.info("Hivemind adapter configured")
else:
    _logger.debug("Hivemind adapter not configured")
