"""Logseq integration for OKTIMAS.

Logseq (unverified) [1060] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/logseq/logseq

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_LOGSEQ_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LOGSEQ_2_ENDPOINT = _val
        break
_LOGSEQ_2_AVAILABLE = bool(_LOGSEQ_2_ENDPOINT)
_LOGSEQ_2_IMPORT_ERROR = None if _LOGSEQ_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Logseq adapter"
)


_logger = logging.getLogger("oktimas.logseq_2")


def is_logseq_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LOGSEQ_2_AVAILABLE


def logseq_2_memory_add(text: str, namespace: str = "logseq_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Logseq namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def logseq_2_memory_search(query: str, namespace: str = "logseq_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Logseq notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def logseq_2_get_info() -> dict:
    """Return Logseq integration info for discovery/registry."""
    return {
        "name": "Logseq",
        "repo": "https://github.com/logseq/logseq",
        "license": "unverified",
        "kind": "adapter",
        "available": _LOGSEQ_2_AVAILABLE,
        "load_error": _LOGSEQ_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_logseq_2_available",
            "logseq_2_memory_add",
            "logseq_2_memory_search",
        ],
    }


__all__ = [
    "is_logseq_2_available",
    "logseq_2_memory_add",
    "logseq_2_memory_search",
    "logseq_2_get_info",
]

if _LOGSEQ_2_AVAILABLE:
    _logger.info("Logseq adapter configured")
else:
    _logger.debug("Logseq adapter not configured")
