"""IBM Granite integration for OKTIMAS.

IBM Granite (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ibm-granite/granite-3.0-language-models

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('IBM_GRANITE_URL',)
_IBM_GRANITE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _IBM_GRANITE_ENDPOINT = _val
        break
_IBM_GRANITE_AVAILABLE = bool(_IBM_GRANITE_ENDPOINT)
_IBM_GRANITE_IMPORT_ERROR = None if _IBM_GRANITE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the IBM Granite adapter"
)


_logger = logging.getLogger("oktimas.ibm_granite")


def is_ibm_granite_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _IBM_GRANITE_AVAILABLE


def ibm_granite_memory_add(text: str, namespace: str = "ibm_granite") -> str:
    """Store a note in the OKTIMAS memory layer under the IBM Granite namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ibm_granite_memory_search(query: str, namespace: str = "ibm_granite", k: int = 3) -> list:
    """Search OKTIMAS memory for IBM Granite notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ibm_granite_get_info() -> dict:
    """Return IBM Granite integration info for discovery/registry."""
    return {
        "name": "IBM Granite",
        "repo": "https://github.com/ibm-granite/granite-3.0-language-models",
        "license": "unverified",
        "kind": "adapter",
        "available": _IBM_GRANITE_AVAILABLE,
        "load_error": _IBM_GRANITE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ibm_granite_available",
            "ibm_granite_memory_add",
            "ibm_granite_memory_search",
        ],
    }


__all__ = [
    "is_ibm_granite_available",
    "ibm_granite_memory_add",
    "ibm_granite_memory_search",
    "ibm_granite_get_info",
]

if _IBM_GRANITE_AVAILABLE:
    _logger.info("IBM Granite adapter configured")
else:
    _logger.debug("IBM Granite adapter not configured")
