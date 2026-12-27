"""netenglabs/suzieq integration for OKTIMAS.

netenglabs/suzieq (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/netenglabs/suzieq

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NETENGLABS_SUZIEQ_URL',)
_NETENGLABS_SUZIEQ_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NETENGLABS_SUZIEQ_ENDPOINT = _val
        break
_NETENGLABS_SUZIEQ_AVAILABLE = bool(_NETENGLABS_SUZIEQ_ENDPOINT)
_NETENGLABS_SUZIEQ_IMPORT_ERROR = None if _NETENGLABS_SUZIEQ_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the netenglabs/suzieq adapter"
)


_logger = logging.getLogger("oktimas.netenglabs_suzieq")


def is_netenglabs_suzieq_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NETENGLABS_SUZIEQ_AVAILABLE


def netenglabs_suzieq_memory_add(text: str, namespace: str = "netenglabs_suzieq") -> str:
    """Store a note in the OKTIMAS memory layer under the netenglabs/suzieq namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def netenglabs_suzieq_memory_search(query: str, namespace: str = "netenglabs_suzieq", k: int = 3) -> list:
    """Search OKTIMAS memory for netenglabs/suzieq notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def netenglabs_suzieq_get_info() -> dict:
    """Return netenglabs/suzieq integration info for discovery/registry."""
    return {
        "name": "netenglabs/suzieq",
        "repo": "https://github.com/netenglabs/suzieq",
        "license": "unverified",
        "kind": "adapter",
        "available": _NETENGLABS_SUZIEQ_AVAILABLE,
        "load_error": _NETENGLABS_SUZIEQ_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_netenglabs_suzieq_available",
            "netenglabs_suzieq_memory_add",
            "netenglabs_suzieq_memory_search",
        ],
    }


__all__ = [
    "is_netenglabs_suzieq_available",
    "netenglabs_suzieq_memory_add",
    "netenglabs_suzieq_memory_search",
    "netenglabs_suzieq_get_info",
]

if _NETENGLABS_SUZIEQ_AVAILABLE:
    _logger.info("netenglabs/suzieq adapter configured")
else:
    _logger.debug("netenglabs/suzieq adapter not configured")
