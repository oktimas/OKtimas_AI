"""Mini-Omni integration for OKTIMAS.

Mini-Omni (unverified) [200] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gpt-omni/mini-omni

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MINI_OMNI_URL',)
_MINI_OMNI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MINI_OMNI_ENDPOINT = _val
        break
_MINI_OMNI_AVAILABLE = bool(_MINI_OMNI_ENDPOINT)
_MINI_OMNI_IMPORT_ERROR = None if _MINI_OMNI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Mini-Omni adapter"
)


_logger = logging.getLogger("oktimas.mini_omni")


def is_mini_omni_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MINI_OMNI_AVAILABLE


def mini_omni_memory_add(text: str, namespace: str = "mini_omni") -> str:
    """Store a note in the OKTIMAS memory layer under the Mini-Omni namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mini_omni_memory_search(query: str, namespace: str = "mini_omni", k: int = 3) -> list:
    """Search OKTIMAS memory for Mini-Omni notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mini_omni_get_info() -> dict:
    """Return Mini-Omni integration info for discovery/registry."""
    return {
        "name": "Mini-Omni",
        "repo": "https://github.com/gpt-omni/mini-omni",
        "license": "unverified",
        "kind": "adapter",
        "available": _MINI_OMNI_AVAILABLE,
        "load_error": _MINI_OMNI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mini_omni_available",
            "mini_omni_memory_add",
            "mini_omni_memory_search",
        ],
    }


__all__ = [
    "is_mini_omni_available",
    "mini_omni_memory_add",
    "mini_omni_memory_search",
    "mini_omni_get_info",
]

if _MINI_OMNI_AVAILABLE:
    _logger.info("Mini-Omni adapter configured")
else:
    _logger.debug("Mini-Omni adapter not configured")
