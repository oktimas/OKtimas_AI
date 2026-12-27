"""k9s integration for OKTIMAS.

k9s (unverified) [393] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/derailed/k9s

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('K9S_URL',)
_K9S_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _K9S_ENDPOINT = _val
        break
_K9S_AVAILABLE = bool(_K9S_ENDPOINT)
_K9S_IMPORT_ERROR = None if _K9S_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the k9s adapter"
)


_logger = logging.getLogger("oktimas.k9s")


def is_k9s_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _K9S_AVAILABLE


def k9s_memory_add(text: str, namespace: str = "k9s") -> str:
    """Store a note in the OKTIMAS memory layer under the k9s namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def k9s_memory_search(query: str, namespace: str = "k9s", k: int = 3) -> list:
    """Search OKTIMAS memory for k9s notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def k9s_get_info() -> dict:
    """Return k9s integration info for discovery/registry."""
    return {
        "name": "k9s",
        "repo": "https://github.com/derailed/k9s",
        "license": "unverified",
        "kind": "adapter",
        "available": _K9S_AVAILABLE,
        "load_error": _K9S_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_k9s_available",
            "k9s_memory_add",
            "k9s_memory_search",
        ],
    }


__all__ = [
    "is_k9s_available",
    "k9s_memory_add",
    "k9s_memory_search",
    "k9s_get_info",
]

if _K9S_AVAILABLE:
    _logger.info("k9s adapter configured")
else:
    _logger.debug("k9s adapter not configured")
