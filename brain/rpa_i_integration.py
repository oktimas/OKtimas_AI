"""RPA integration for OKTIMAS.

RPA (NOASSERTION) [40] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/A9T9/RPA

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RPA_I_URL',)
_RPA_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RPA_I_ENDPOINT = _val
        break
_RPA_I_AVAILABLE = bool(_RPA_I_ENDPOINT)
_RPA_I_IMPORT_ERROR = None if _RPA_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RPA adapter"
)


_logger = logging.getLogger("oktimas.rpa_i")


def is_rpa_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RPA_I_AVAILABLE


def rpa_i_memory_add(text: str, namespace: str = "rpa_i") -> str:
    """Store a note in the OKTIMAS memory layer under the RPA namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rpa_i_memory_search(query: str, namespace: str = "rpa_i", k: int = 3) -> list:
    """Search OKTIMAS memory for RPA notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rpa_i_get_info() -> dict:
    """Return RPA integration info for discovery/registry."""
    return {
        "name": "RPA",
        "repo": "https://github.com/A9T9/RPA",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _RPA_I_AVAILABLE,
        "load_error": _RPA_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rpa_i_available",
            "rpa_i_memory_add",
            "rpa_i_memory_search",
        ],
    }


__all__ = [
    "is_rpa_i_available",
    "rpa_i_memory_add",
    "rpa_i_memory_search",
    "rpa_i_get_info",
]

if _RPA_I_AVAILABLE:
    _logger.info("RPA adapter configured")
else:
    _logger.debug("RPA adapter not configured")
