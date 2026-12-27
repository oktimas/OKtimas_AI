"""opennews/lede integration for OKTIMAS.

opennews/lede (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/opennews/lede

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENNEWS_LEDE_URL',)
_OPENNEWS_LEDE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENNEWS_LEDE_ENDPOINT = _val
        break
_OPENNEWS_LEDE_AVAILABLE = bool(_OPENNEWS_LEDE_ENDPOINT)
_OPENNEWS_LEDE_IMPORT_ERROR = None if _OPENNEWS_LEDE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the opennews/lede adapter"
)


_logger = logging.getLogger("oktimas.opennews_lede")


def is_opennews_lede_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENNEWS_LEDE_AVAILABLE


def opennews_lede_memory_add(text: str, namespace: str = "opennews_lede") -> str:
    """Store a note in the OKTIMAS memory layer under the opennews/lede namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opennews_lede_memory_search(query: str, namespace: str = "opennews_lede", k: int = 3) -> list:
    """Search OKTIMAS memory for opennews/lede notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opennews_lede_get_info() -> dict:
    """Return opennews/lede integration info for discovery/registry."""
    return {
        "name": "opennews/lede",
        "repo": "https://github.com/opennews/lede",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENNEWS_LEDE_AVAILABLE,
        "load_error": _OPENNEWS_LEDE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opennews_lede_available",
            "opennews_lede_memory_add",
            "opennews_lede_memory_search",
        ],
    }


__all__ = [
    "is_opennews_lede_available",
    "opennews_lede_memory_add",
    "opennews_lede_memory_search",
    "opennews_lede_get_info",
]

if _OPENNEWS_LEDE_AVAILABLE:
    _logger.info("opennews/lede adapter configured")
else:
    _logger.debug("opennews/lede adapter not configured")
