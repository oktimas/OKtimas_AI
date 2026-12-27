"""Coq integration for OKTIMAS.

Coq (unverified) [1054] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rocq-prover/rocq

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_COQ_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COQ_ENDPOINT = _val
        break
_COQ_AVAILABLE = bool(_COQ_ENDPOINT)
_COQ_IMPORT_ERROR = None if _COQ_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Coq adapter"
)


_logger = logging.getLogger("oktimas.coq")


def is_coq_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COQ_AVAILABLE


def coq_memory_add(text: str, namespace: str = "coq") -> str:
    """Store a note in the OKTIMAS memory layer under the Coq namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def coq_memory_search(query: str, namespace: str = "coq", k: int = 3) -> list:
    """Search OKTIMAS memory for Coq notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def coq_get_info() -> dict:
    """Return Coq integration info for discovery/registry."""
    return {
        "name": "Coq",
        "repo": "https://github.com/rocq-prover/rocq",
        "license": "unverified",
        "kind": "adapter",
        "available": _COQ_AVAILABLE,
        "load_error": _COQ_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_coq_available",
            "coq_memory_add",
            "coq_memory_search",
        ],
    }


__all__ = [
    "is_coq_available",
    "coq_memory_add",
    "coq_memory_search",
    "coq_get_info",
]

if _COQ_AVAILABLE:
    _logger.info("Coq adapter configured")
else:
    _logger.debug("Coq adapter not configured")
