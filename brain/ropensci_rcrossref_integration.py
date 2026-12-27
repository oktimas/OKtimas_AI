"""ropensci/rcrossref integration for OKTIMAS.

ropensci/rcrossref (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ropensci/rcrossref

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ROPENSCI_RCROSSREF_URL',)
_ROPENSCI_RCROSSREF_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROPENSCI_RCROSSREF_ENDPOINT = _val
        break
_ROPENSCI_RCROSSREF_AVAILABLE = bool(_ROPENSCI_RCROSSREF_ENDPOINT)
_ROPENSCI_RCROSSREF_IMPORT_ERROR = None if _ROPENSCI_RCROSSREF_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ropensci/rcrossref adapter"
)


_logger = logging.getLogger("oktimas.ropensci_rcrossref")


def is_ropensci_rcrossref_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROPENSCI_RCROSSREF_AVAILABLE


def ropensci_rcrossref_memory_add(text: str, namespace: str = "ropensci_rcrossref") -> str:
    """Store a note in the OKTIMAS memory layer under the ropensci/rcrossref namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ropensci_rcrossref_memory_search(query: str, namespace: str = "ropensci_rcrossref", k: int = 3) -> list:
    """Search OKTIMAS memory for ropensci/rcrossref notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ropensci_rcrossref_get_info() -> dict:
    """Return ropensci/rcrossref integration info for discovery/registry."""
    return {
        "name": "ropensci/rcrossref",
        "repo": "https://github.com/ropensci/rcrossref",
        "license": "unverified",
        "kind": "adapter",
        "available": _ROPENSCI_RCROSSREF_AVAILABLE,
        "load_error": _ROPENSCI_RCROSSREF_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ropensci_rcrossref_available",
            "ropensci_rcrossref_memory_add",
            "ropensci_rcrossref_memory_search",
        ],
    }


__all__ = [
    "is_ropensci_rcrossref_available",
    "ropensci_rcrossref_memory_add",
    "ropensci_rcrossref_memory_search",
    "ropensci_rcrossref_get_info",
]

if _ROPENSCI_RCROSSREF_AVAILABLE:
    _logger.info("ropensci/rcrossref adapter configured")
else:
    _logger.debug("ropensci/rcrossref adapter not configured")
