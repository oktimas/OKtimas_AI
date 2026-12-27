"""Philter UCSF integration for OKTIMAS.

Philter UCSF (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bchsi/philter-ucsf

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PHILTER_UCSF_URL',)
_PHILTER_UCSF_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PHILTER_UCSF_ENDPOINT = _val
        break
_PHILTER_UCSF_AVAILABLE = bool(_PHILTER_UCSF_ENDPOINT)
_PHILTER_UCSF_IMPORT_ERROR = None if _PHILTER_UCSF_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Philter UCSF adapter"
)


_logger = logging.getLogger("oktimas.philter_ucsf")


def is_philter_ucsf_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PHILTER_UCSF_AVAILABLE


def philter_ucsf_memory_add(text: str, namespace: str = "philter_ucsf") -> str:
    """Store a note in the OKTIMAS memory layer under the Philter UCSF namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def philter_ucsf_memory_search(query: str, namespace: str = "philter_ucsf", k: int = 3) -> list:
    """Search OKTIMAS memory for Philter UCSF notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def philter_ucsf_get_info() -> dict:
    """Return Philter UCSF integration info for discovery/registry."""
    return {
        "name": "Philter UCSF",
        "repo": "https://github.com/bchsi/philter-ucsf",
        "license": "unverified",
        "kind": "adapter",
        "available": _PHILTER_UCSF_AVAILABLE,
        "load_error": _PHILTER_UCSF_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_philter_ucsf_available",
            "philter_ucsf_memory_add",
            "philter_ucsf_memory_search",
        ],
    }


__all__ = [
    "is_philter_ucsf_available",
    "philter_ucsf_memory_add",
    "philter_ucsf_memory_search",
    "philter_ucsf_get_info",
]

if _PHILTER_UCSF_AVAILABLE:
    _logger.info("Philter UCSF adapter configured")
else:
    _logger.debug("Philter UCSF adapter not configured")
