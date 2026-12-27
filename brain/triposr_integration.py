"""TripoSR integration for OKTIMAS.

TripoSR (unverified) [578] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/VAST-AI-Research/TripoSR

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TRIPOSR_URL',)
_TRIPOSR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TRIPOSR_ENDPOINT = _val
        break
_TRIPOSR_AVAILABLE = bool(_TRIPOSR_ENDPOINT)
_TRIPOSR_IMPORT_ERROR = None if _TRIPOSR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TripoSR adapter"
)


_logger = logging.getLogger("oktimas.triposr")


def is_triposr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TRIPOSR_AVAILABLE


def triposr_memory_add(text: str, namespace: str = "triposr") -> str:
    """Store a note in the OKTIMAS memory layer under the TripoSR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def triposr_memory_search(query: str, namespace: str = "triposr", k: int = 3) -> list:
    """Search OKTIMAS memory for TripoSR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def triposr_get_info() -> dict:
    """Return TripoSR integration info for discovery/registry."""
    return {
        "name": "TripoSR",
        "repo": "https://github.com/VAST-AI-Research/TripoSR",
        "license": "unverified",
        "kind": "adapter",
        "available": _TRIPOSR_AVAILABLE,
        "load_error": _TRIPOSR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_triposr_available",
            "triposr_memory_add",
            "triposr_memory_search",
        ],
    }


__all__ = [
    "is_triposr_available",
    "triposr_memory_add",
    "triposr_memory_search",
    "triposr_get_info",
]

if _TRIPOSR_AVAILABLE:
    _logger.info("TripoSR adapter configured")
else:
    _logger.debug("TripoSR adapter not configured")
