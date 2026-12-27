"""TrustRAG integration for OKTIMAS.

TrustRAG (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gomate-community/trustrag

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TRUSTRAG_URL',)
_TRUSTRAG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TRUSTRAG_ENDPOINT = _val
        break
_TRUSTRAG_AVAILABLE = bool(_TRUSTRAG_ENDPOINT)
_TRUSTRAG_IMPORT_ERROR = None if _TRUSTRAG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TrustRAG adapter"
)


_logger = logging.getLogger("oktimas.trustrag")


def is_trustrag_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TRUSTRAG_AVAILABLE


def trustrag_memory_add(text: str, namespace: str = "trustrag") -> str:
    """Store a note in the OKTIMAS memory layer under the TrustRAG namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def trustrag_memory_search(query: str, namespace: str = "trustrag", k: int = 3) -> list:
    """Search OKTIMAS memory for TrustRAG notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def trustrag_get_info() -> dict:
    """Return TrustRAG integration info for discovery/registry."""
    return {
        "name": "TrustRAG",
        "repo": "https://github.com/gomate-community/trustrag",
        "license": "unverified",
        "kind": "adapter",
        "available": _TRUSTRAG_AVAILABLE,
        "load_error": _TRUSTRAG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_trustrag_available",
            "trustrag_memory_add",
            "trustrag_memory_search",
        ],
    }


__all__ = [
    "is_trustrag_available",
    "trustrag_memory_add",
    "trustrag_memory_search",
    "trustrag_get_info",
]

if _TRUSTRAG_AVAILABLE:
    _logger.info("TrustRAG adapter configured")
else:
    _logger.debug("TrustRAG adapter not configured")
