"""CML integration for OKTIMAS.

CML (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/iterative/cml

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CML_URL',)
_CML_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CML_ENDPOINT = _val
        break
_CML_AVAILABLE = bool(_CML_ENDPOINT)
_CML_IMPORT_ERROR = None if _CML_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CML adapter"
)


_logger = logging.getLogger("oktimas.cml")


def is_cml_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CML_AVAILABLE


def cml_memory_add(text: str, namespace: str = "cml") -> str:
    """Store a note in the OKTIMAS memory layer under the CML namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cml_memory_search(query: str, namespace: str = "cml", k: int = 3) -> list:
    """Search OKTIMAS memory for CML notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cml_get_info() -> dict:
    """Return CML integration info for discovery/registry."""
    return {
        "name": "CML",
        "repo": "https://github.com/iterative/cml",
        "license": "unverified",
        "kind": "adapter",
        "available": _CML_AVAILABLE,
        "load_error": _CML_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cml_available",
            "cml_memory_add",
            "cml_memory_search",
        ],
    }


__all__ = [
    "is_cml_available",
    "cml_memory_add",
    "cml_memory_search",
    "cml_get_info",
]

if _CML_AVAILABLE:
    _logger.info("CML adapter configured")
else:
    _logger.debug("CML adapter not configured")
