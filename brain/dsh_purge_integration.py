"""dsh-purge integration for OKTIMAS.

dsh-purge (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kingcharleslzy-ai/dsh-purge

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DSH_PURGE_URL',)
_DSH_PURGE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DSH_PURGE_ENDPOINT = _val
        break
_DSH_PURGE_AVAILABLE = bool(_DSH_PURGE_ENDPOINT)
_DSH_PURGE_IMPORT_ERROR = None if _DSH_PURGE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dsh-purge adapter"
)


_logger = logging.getLogger("oktimas.dsh_purge")


def is_dsh_purge_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DSH_PURGE_AVAILABLE


def dsh_purge_memory_add(text: str, namespace: str = "dsh_purge") -> str:
    """Store a note in the OKTIMAS memory layer under the dsh-purge namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dsh_purge_memory_search(query: str, namespace: str = "dsh_purge", k: int = 3) -> list:
    """Search OKTIMAS memory for dsh-purge notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dsh_purge_get_info() -> dict:
    """Return dsh-purge integration info for discovery/registry."""
    return {
        "name": "dsh-purge",
        "repo": "https://github.com/kingcharleslzy-ai/dsh-purge",
        "license": "unverified",
        "kind": "adapter",
        "available": _DSH_PURGE_AVAILABLE,
        "load_error": _DSH_PURGE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dsh_purge_available",
            "dsh_purge_memory_add",
            "dsh_purge_memory_search",
        ],
    }


__all__ = [
    "is_dsh_purge_available",
    "dsh_purge_memory_add",
    "dsh_purge_memory_search",
    "dsh_purge_get_info",
]

if _DSH_PURGE_AVAILABLE:
    _logger.info("dsh-purge adapter configured")
else:
    _logger.debug("dsh-purge adapter not configured")
