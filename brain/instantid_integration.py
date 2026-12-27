"""instantX-research/InstantID integration for OKTIMAS.

instantX-research/InstantID (Apache-2.0) [1653] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/instantX-research/InstantID

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('INSTANTID_URL',)
_INSTANTID_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INSTANTID_ENDPOINT = _val
        break
_INSTANTID_AVAILABLE = bool(_INSTANTID_ENDPOINT)
_INSTANTID_IMPORT_ERROR = None if _INSTANTID_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the instantX-research/InstantID adapter"
)


_logger = logging.getLogger("oktimas.instantid")


def is_instantid_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INSTANTID_AVAILABLE


def instantid_memory_add(text: str, namespace: str = "instantid") -> str:
    """Store a note in the OKTIMAS memory layer under the instantX-research/InstantID namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def instantid_memory_search(query: str, namespace: str = "instantid", k: int = 3) -> list:
    """Search OKTIMAS memory for instantX-research/InstantID notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def instantid_get_info() -> dict:
    """Return instantX-research/InstantID integration info for discovery/registry."""
    return {
        "name": "instantX-research/InstantID",
        "repo": "https://github.com/instantX-research/InstantID",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _INSTANTID_AVAILABLE,
        "load_error": _INSTANTID_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_instantid_available",
            "instantid_memory_add",
            "instantid_memory_search",
        ],
    }


__all__ = [
    "is_instantid_available",
    "instantid_memory_add",
    "instantid_memory_search",
    "instantid_get_info",
]

if _INSTANTID_AVAILABLE:
    _logger.info("instantX-research/InstantID adapter configured")
else:
    _logger.debug("instantX-research/InstantID adapter not configured")
