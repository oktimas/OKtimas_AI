"""openwiki integration for OKTIMAS.

openwiki (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/langchain-ai/openwiki

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENWIKI_URL',)
_OPENWIKI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENWIKI_ENDPOINT = _val
        break
_OPENWIKI_AVAILABLE = bool(_OPENWIKI_ENDPOINT)
_OPENWIKI_IMPORT_ERROR = None if _OPENWIKI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openwiki adapter"
)


_logger = logging.getLogger("oktimas.openwiki")


def is_openwiki_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENWIKI_AVAILABLE


def openwiki_memory_add(text: str, namespace: str = "openwiki") -> str:
    """Store a note in the OKTIMAS memory layer under the openwiki namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openwiki_memory_search(query: str, namespace: str = "openwiki", k: int = 3) -> list:
    """Search OKTIMAS memory for openwiki notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openwiki_get_info() -> dict:
    """Return openwiki integration info for discovery/registry."""
    return {
        "name": "openwiki",
        "repo": "https://github.com/langchain-ai/openwiki",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENWIKI_AVAILABLE,
        "load_error": _OPENWIKI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openwiki_available",
            "openwiki_memory_add",
            "openwiki_memory_search",
        ],
    }


__all__ = [
    "is_openwiki_available",
    "openwiki_memory_add",
    "openwiki_memory_search",
    "openwiki_get_info",
]

if _OPENWIKI_AVAILABLE:
    _logger.info("openwiki adapter configured")
else:
    _logger.debug("openwiki adapter not configured")
