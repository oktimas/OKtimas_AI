"""OpenDTU integration for OKTIMAS.

OpenDTU (unverified) [832] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tbnobody/OpenDTU

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENDTU_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENDTU_ENDPOINT = _val
        break
_OPENDTU_AVAILABLE = bool(_OPENDTU_ENDPOINT)
_OPENDTU_IMPORT_ERROR = None if _OPENDTU_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenDTU adapter"
)


_logger = logging.getLogger("oktimas.opendtu")


def is_opendtu_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENDTU_AVAILABLE


def opendtu_memory_add(text: str, namespace: str = "opendtu") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenDTU namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opendtu_memory_search(query: str, namespace: str = "opendtu", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenDTU notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opendtu_get_info() -> dict:
    """Return OpenDTU integration info for discovery/registry."""
    return {
        "name": "OpenDTU",
        "repo": "https://github.com/tbnobody/OpenDTU",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENDTU_AVAILABLE,
        "load_error": _OPENDTU_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opendtu_available",
            "opendtu_memory_add",
            "opendtu_memory_search",
        ],
    }


__all__ = [
    "is_opendtu_available",
    "opendtu_memory_add",
    "opendtu_memory_search",
    "opendtu_get_info",
]

if _OPENDTU_AVAILABLE:
    _logger.info("OpenDTU adapter configured")
else:
    _logger.debug("OpenDTU adapter not configured")
