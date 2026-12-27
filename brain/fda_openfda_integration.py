"""FDA/openfda integration for OKTIMAS.

FDA/openfda (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/FDA/openfda

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FDA_OPENFDA_URL',)
_FDA_OPENFDA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FDA_OPENFDA_ENDPOINT = _val
        break
_FDA_OPENFDA_AVAILABLE = bool(_FDA_OPENFDA_ENDPOINT)
_FDA_OPENFDA_IMPORT_ERROR = None if _FDA_OPENFDA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the FDA/openfda adapter"
)


_logger = logging.getLogger("oktimas.fda_openfda")


def is_fda_openfda_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FDA_OPENFDA_AVAILABLE


def fda_openfda_memory_add(text: str, namespace: str = "fda_openfda") -> str:
    """Store a note in the OKTIMAS memory layer under the FDA/openfda namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fda_openfda_memory_search(query: str, namespace: str = "fda_openfda", k: int = 3) -> list:
    """Search OKTIMAS memory for FDA/openfda notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fda_openfda_get_info() -> dict:
    """Return FDA/openfda integration info for discovery/registry."""
    return {
        "name": "FDA/openfda",
        "repo": "https://github.com/FDA/openfda",
        "license": "unverified",
        "kind": "adapter",
        "available": _FDA_OPENFDA_AVAILABLE,
        "load_error": _FDA_OPENFDA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fda_openfda_available",
            "fda_openfda_memory_add",
            "fda_openfda_memory_search",
        ],
    }


__all__ = [
    "is_fda_openfda_available",
    "fda_openfda_memory_add",
    "fda_openfda_memory_search",
    "fda_openfda_get_info",
]

if _FDA_OPENFDA_AVAILABLE:
    _logger.info("FDA/openfda adapter configured")
else:
    _logger.debug("FDA/openfda adapter not configured")
