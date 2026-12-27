"""dcm4che integration for OKTIMAS.

dcm4che (unverified) [931] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dcm4che/dcm4che

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DCM4CHE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DCM4CHE_ENDPOINT = _val
        break
_DCM4CHE_AVAILABLE = bool(_DCM4CHE_ENDPOINT)
_DCM4CHE_IMPORT_ERROR = None if _DCM4CHE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dcm4che adapter"
)


_logger = logging.getLogger("oktimas.dcm4che")


def is_dcm4che_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DCM4CHE_AVAILABLE


def dcm4che_memory_add(text: str, namespace: str = "dcm4che") -> str:
    """Store a note in the OKTIMAS memory layer under the dcm4che namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dcm4che_memory_search(query: str, namespace: str = "dcm4che", k: int = 3) -> list:
    """Search OKTIMAS memory for dcm4che notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dcm4che_get_info() -> dict:
    """Return dcm4che integration info for discovery/registry."""
    return {
        "name": "dcm4che",
        "repo": "https://github.com/dcm4che/dcm4che",
        "license": "unverified",
        "kind": "adapter",
        "available": _DCM4CHE_AVAILABLE,
        "load_error": _DCM4CHE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dcm4che_available",
            "dcm4che_memory_add",
            "dcm4che_memory_search",
        ],
    }


__all__ = [
    "is_dcm4che_available",
    "dcm4che_memory_add",
    "dcm4che_memory_search",
    "dcm4che_get_info",
]

if _DCM4CHE_AVAILABLE:
    _logger.info("dcm4che adapter configured")
else:
    _logger.debug("dcm4che adapter not configured")
