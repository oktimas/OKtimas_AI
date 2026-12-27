"""ropensci/rorcid integration for OKTIMAS.

ropensci/rorcid (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ropensci/rorcid

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ROPENSCI_RORCID_URL',)
_ROPENSCI_RORCID_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROPENSCI_RORCID_ENDPOINT = _val
        break
_ROPENSCI_RORCID_AVAILABLE = bool(_ROPENSCI_RORCID_ENDPOINT)
_ROPENSCI_RORCID_IMPORT_ERROR = None if _ROPENSCI_RORCID_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ropensci/rorcid adapter"
)


_logger = logging.getLogger("oktimas.ropensci_rorcid")


def is_ropensci_rorcid_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROPENSCI_RORCID_AVAILABLE


def ropensci_rorcid_memory_add(text: str, namespace: str = "ropensci_rorcid") -> str:
    """Store a note in the OKTIMAS memory layer under the ropensci/rorcid namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ropensci_rorcid_memory_search(query: str, namespace: str = "ropensci_rorcid", k: int = 3) -> list:
    """Search OKTIMAS memory for ropensci/rorcid notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ropensci_rorcid_get_info() -> dict:
    """Return ropensci/rorcid integration info for discovery/registry."""
    return {
        "name": "ropensci/rorcid",
        "repo": "https://github.com/ropensci/rorcid",
        "license": "unverified",
        "kind": "adapter",
        "available": _ROPENSCI_RORCID_AVAILABLE,
        "load_error": _ROPENSCI_RORCID_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ropensci_rorcid_available",
            "ropensci_rorcid_memory_add",
            "ropensci_rorcid_memory_search",
        ],
    }


__all__ = [
    "is_ropensci_rorcid_available",
    "ropensci_rorcid_memory_add",
    "ropensci_rorcid_memory_search",
    "ropensci_rorcid_get_info",
]

if _ROPENSCI_RORCID_AVAILABLE:
    _logger.info("ropensci/rorcid adapter configured")
else:
    _logger.debug("ropensci/rorcid adapter not configured")
