"""ProcTHOR integration for OKTIMAS.

ProcTHOR (unverified) [535] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/allenai/procthor

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PROCTHOR_URL',)
_PROCTHOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PROCTHOR_ENDPOINT = _val
        break
_PROCTHOR_AVAILABLE = bool(_PROCTHOR_ENDPOINT)
_PROCTHOR_IMPORT_ERROR = None if _PROCTHOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ProcTHOR adapter"
)


_logger = logging.getLogger("oktimas.procthor")


def is_procthor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PROCTHOR_AVAILABLE


def procthor_memory_add(text: str, namespace: str = "procthor") -> str:
    """Store a note in the OKTIMAS memory layer under the ProcTHOR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def procthor_memory_search(query: str, namespace: str = "procthor", k: int = 3) -> list:
    """Search OKTIMAS memory for ProcTHOR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def procthor_get_info() -> dict:
    """Return ProcTHOR integration info for discovery/registry."""
    return {
        "name": "ProcTHOR",
        "repo": "https://github.com/allenai/procthor",
        "license": "unverified",
        "kind": "adapter",
        "available": _PROCTHOR_AVAILABLE,
        "load_error": _PROCTHOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_procthor_available",
            "procthor_memory_add",
            "procthor_memory_search",
        ],
    }


__all__ = [
    "is_procthor_available",
    "procthor_memory_add",
    "procthor_memory_search",
    "procthor_get_info",
]

if _PROCTHOR_AVAILABLE:
    _logger.info("ProcTHOR adapter configured")
else:
    _logger.debug("ProcTHOR adapter not configured")
