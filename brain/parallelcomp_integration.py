"""ParallelComp integration for OKTIMAS.

ParallelComp (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/menik1126/parallelcomp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PARALLELCOMP_URL',)
_PARALLELCOMP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PARALLELCOMP_ENDPOINT = _val
        break
_PARALLELCOMP_AVAILABLE = bool(_PARALLELCOMP_ENDPOINT)
_PARALLELCOMP_IMPORT_ERROR = None if _PARALLELCOMP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ParallelComp adapter"
)


_logger = logging.getLogger("oktimas.parallelcomp")


def is_parallelcomp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PARALLELCOMP_AVAILABLE


def parallelcomp_memory_add(text: str, namespace: str = "parallelcomp") -> str:
    """Store a note in the OKTIMAS memory layer under the ParallelComp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def parallelcomp_memory_search(query: str, namespace: str = "parallelcomp", k: int = 3) -> list:
    """Search OKTIMAS memory for ParallelComp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def parallelcomp_get_info() -> dict:
    """Return ParallelComp integration info for discovery/registry."""
    return {
        "name": "ParallelComp",
        "repo": "https://github.com/menik1126/parallelcomp",
        "license": "unverified",
        "kind": "adapter",
        "available": _PARALLELCOMP_AVAILABLE,
        "load_error": _PARALLELCOMP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_parallelcomp_available",
            "parallelcomp_memory_add",
            "parallelcomp_memory_search",
        ],
    }


__all__ = [
    "is_parallelcomp_available",
    "parallelcomp_memory_add",
    "parallelcomp_memory_search",
    "parallelcomp_get_info",
]

if _PARALLELCOMP_AVAILABLE:
    _logger.info("ParallelComp adapter configured")
else:
    _logger.debug("ParallelComp adapter not configured")
