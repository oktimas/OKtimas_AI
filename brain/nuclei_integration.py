"""Nuclei integration for OKTIMAS.

Nuclei (unverified) [426] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/projectdiscovery/nuclei

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_NUCLEI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NUCLEI_ENDPOINT = _val
        break
_NUCLEI_AVAILABLE = bool(_NUCLEI_ENDPOINT)
_NUCLEI_IMPORT_ERROR = None if _NUCLEI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Nuclei adapter"
)


_logger = logging.getLogger("oktimas.nuclei")


def is_nuclei_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NUCLEI_AVAILABLE


def nuclei_memory_add(text: str, namespace: str = "nuclei") -> str:
    """Store a note in the OKTIMAS memory layer under the Nuclei namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nuclei_memory_search(query: str, namespace: str = "nuclei", k: int = 3) -> list:
    """Search OKTIMAS memory for Nuclei notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nuclei_get_info() -> dict:
    """Return Nuclei integration info for discovery/registry."""
    return {
        "name": "Nuclei",
        "repo": "https://github.com/projectdiscovery/nuclei",
        "license": "unverified",
        "kind": "adapter",
        "available": _NUCLEI_AVAILABLE,
        "load_error": _NUCLEI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nuclei_available",
            "nuclei_memory_add",
            "nuclei_memory_search",
        ],
    }


__all__ = [
    "is_nuclei_available",
    "nuclei_memory_add",
    "nuclei_memory_search",
    "nuclei_get_info",
]

if _NUCLEI_AVAILABLE:
    _logger.info("Nuclei adapter configured")
else:
    _logger.debug("Nuclei adapter not configured")
