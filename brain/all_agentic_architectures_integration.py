"""all-agentic-architectures integration for OKTIMAS.

all-agentic-architectures (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/FareedKhan-dev/all-agentic-architectures

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ALL_AGENTIC_ARCHITECTURES_URL',)
_ALL_AGENTIC_ARCHITECTURES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ALL_AGENTIC_ARCHITECTURES_ENDPOINT = _val
        break
_ALL_AGENTIC_ARCHITECTURES_AVAILABLE = bool(_ALL_AGENTIC_ARCHITECTURES_ENDPOINT)
_ALL_AGENTIC_ARCHITECTURES_IMPORT_ERROR = None if _ALL_AGENTIC_ARCHITECTURES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the all-agentic-architectures adapter"
)


_logger = logging.getLogger("oktimas.all_agentic_architectures")


def is_all_agentic_architectures_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ALL_AGENTIC_ARCHITECTURES_AVAILABLE


def all_agentic_architectures_memory_add(text: str, namespace: str = "all_agentic_architectures") -> str:
    """Store a note in the OKTIMAS memory layer under the all-agentic-architectures namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def all_agentic_architectures_memory_search(query: str, namespace: str = "all_agentic_architectures", k: int = 3) -> list:
    """Search OKTIMAS memory for all-agentic-architectures notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def all_agentic_architectures_get_info() -> dict:
    """Return all-agentic-architectures integration info for discovery/registry."""
    return {
        "name": "all-agentic-architectures",
        "repo": "https://github.com/FareedKhan-dev/all-agentic-architectures",
        "license": "unverified",
        "kind": "adapter",
        "available": _ALL_AGENTIC_ARCHITECTURES_AVAILABLE,
        "load_error": _ALL_AGENTIC_ARCHITECTURES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_all_agentic_architectures_available",
            "all_agentic_architectures_memory_add",
            "all_agentic_architectures_memory_search",
        ],
    }


__all__ = [
    "is_all_agentic_architectures_available",
    "all_agentic_architectures_memory_add",
    "all_agentic_architectures_memory_search",
    "all_agentic_architectures_get_info",
]

if _ALL_AGENTIC_ARCHITECTURES_AVAILABLE:
    _logger.info("all-agentic-architectures adapter configured")
else:
    _logger.debug("all-agentic-architectures adapter not configured")
