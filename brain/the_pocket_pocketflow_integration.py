"""PocketFlow integration for OKTIMAS.

PocketFlow (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/the-pocket/pocketflow

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('THE_POCKET_POCKETFLOW_URL',)
_THE_POCKET_POCKETFLOW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _THE_POCKET_POCKETFLOW_ENDPOINT = _val
        break
_THE_POCKET_POCKETFLOW_AVAILABLE = bool(_THE_POCKET_POCKETFLOW_ENDPOINT)
_THE_POCKET_POCKETFLOW_IMPORT_ERROR = None if _THE_POCKET_POCKETFLOW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PocketFlow adapter"
)


_logger = logging.getLogger("oktimas.the_pocket_pocketflow")


def is_the_pocket_pocketflow_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _THE_POCKET_POCKETFLOW_AVAILABLE


def the_pocket_pocketflow_memory_add(text: str, namespace: str = "the_pocket_pocketflow") -> str:
    """Store a note in the OKTIMAS memory layer under the PocketFlow namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def the_pocket_pocketflow_memory_search(query: str, namespace: str = "the_pocket_pocketflow", k: int = 3) -> list:
    """Search OKTIMAS memory for PocketFlow notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def the_pocket_pocketflow_get_info() -> dict:
    """Return PocketFlow integration info for discovery/registry."""
    return {
        "name": "PocketFlow",
        "repo": "https://github.com/the-pocket/pocketflow",
        "license": "MIT",
        "kind": "adapter",
        "available": _THE_POCKET_POCKETFLOW_AVAILABLE,
        "load_error": _THE_POCKET_POCKETFLOW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_the_pocket_pocketflow_available",
            "the_pocket_pocketflow_memory_add",
            "the_pocket_pocketflow_memory_search",
        ],
    }


__all__ = [
    "is_the_pocket_pocketflow_available",
    "the_pocket_pocketflow_memory_add",
    "the_pocket_pocketflow_memory_search",
    "the_pocket_pocketflow_get_info",
]

if _THE_POCKET_POCKETFLOW_AVAILABLE:
    _logger.info("PocketFlow adapter configured")
else:
    _logger.debug("PocketFlow adapter not configured")
