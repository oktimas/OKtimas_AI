"""mtconnect/cppagent integration for OKTIMAS.

mtconnect/cppagent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mtconnect/cppagent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MTCONNECT_CPPAGENT_URL',)
_MTCONNECT_CPPAGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MTCONNECT_CPPAGENT_ENDPOINT = _val
        break
_MTCONNECT_CPPAGENT_AVAILABLE = bool(_MTCONNECT_CPPAGENT_ENDPOINT)
_MTCONNECT_CPPAGENT_IMPORT_ERROR = None if _MTCONNECT_CPPAGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mtconnect/cppagent adapter"
)


_logger = logging.getLogger("oktimas.mtconnect_cppagent")


def is_mtconnect_cppagent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MTCONNECT_CPPAGENT_AVAILABLE


def mtconnect_cppagent_memory_add(text: str, namespace: str = "mtconnect_cppagent") -> str:
    """Store a note in the OKTIMAS memory layer under the mtconnect/cppagent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mtconnect_cppagent_memory_search(query: str, namespace: str = "mtconnect_cppagent", k: int = 3) -> list:
    """Search OKTIMAS memory for mtconnect/cppagent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mtconnect_cppagent_get_info() -> dict:
    """Return mtconnect/cppagent integration info for discovery/registry."""
    return {
        "name": "mtconnect/cppagent",
        "repo": "https://github.com/mtconnect/cppagent",
        "license": "unverified",
        "kind": "adapter",
        "available": _MTCONNECT_CPPAGENT_AVAILABLE,
        "load_error": _MTCONNECT_CPPAGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mtconnect_cppagent_available",
            "mtconnect_cppagent_memory_add",
            "mtconnect_cppagent_memory_search",
        ],
    }


__all__ = [
    "is_mtconnect_cppagent_available",
    "mtconnect_cppagent_memory_add",
    "mtconnect_cppagent_memory_search",
    "mtconnect_cppagent_get_info",
]

if _MTCONNECT_CPPAGENT_AVAILABLE:
    _logger.info("mtconnect/cppagent adapter configured")
else:
    _logger.debug("mtconnect/cppagent adapter not configured")
