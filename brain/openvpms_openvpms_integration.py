"""openvpms/openvpms integration for OKTIMAS.

openvpms/openvpms (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openvpms/openvpms

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENVPMS_OPENVPMS_URL',)
_OPENVPMS_OPENVPMS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENVPMS_OPENVPMS_ENDPOINT = _val
        break
_OPENVPMS_OPENVPMS_AVAILABLE = bool(_OPENVPMS_OPENVPMS_ENDPOINT)
_OPENVPMS_OPENVPMS_IMPORT_ERROR = None if _OPENVPMS_OPENVPMS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openvpms/openvpms adapter"
)


_logger = logging.getLogger("oktimas.openvpms_openvpms")


def is_openvpms_openvpms_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENVPMS_OPENVPMS_AVAILABLE


def openvpms_openvpms_memory_add(text: str, namespace: str = "openvpms_openvpms") -> str:
    """Store a note in the OKTIMAS memory layer under the openvpms/openvpms namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openvpms_openvpms_memory_search(query: str, namespace: str = "openvpms_openvpms", k: int = 3) -> list:
    """Search OKTIMAS memory for openvpms/openvpms notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openvpms_openvpms_get_info() -> dict:
    """Return openvpms/openvpms integration info for discovery/registry."""
    return {
        "name": "openvpms/openvpms",
        "repo": "https://github.com/openvpms/openvpms",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENVPMS_OPENVPMS_AVAILABLE,
        "load_error": _OPENVPMS_OPENVPMS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openvpms_openvpms_available",
            "openvpms_openvpms_memory_add",
            "openvpms_openvpms_memory_search",
        ],
    }


__all__ = [
    "is_openvpms_openvpms_available",
    "openvpms_openvpms_memory_add",
    "openvpms_openvpms_memory_search",
    "openvpms_openvpms_get_info",
]

if _OPENVPMS_OPENVPMS_AVAILABLE:
    _logger.info("openvpms/openvpms adapter configured")
else:
    _logger.debug("openvpms/openvpms adapter not configured")
