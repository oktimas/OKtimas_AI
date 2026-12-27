"""OpenNMS/opennms integration for OKTIMAS.

OpenNMS/opennms (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenNMS/opennms

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENNMS_OPENNMS_URL',)
_OPENNMS_OPENNMS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENNMS_OPENNMS_ENDPOINT = _val
        break
_OPENNMS_OPENNMS_AVAILABLE = bool(_OPENNMS_OPENNMS_ENDPOINT)
_OPENNMS_OPENNMS_IMPORT_ERROR = None if _OPENNMS_OPENNMS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenNMS/opennms adapter"
)


_logger = logging.getLogger("oktimas.opennms_opennms")


def is_opennms_opennms_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENNMS_OPENNMS_AVAILABLE


def opennms_opennms_memory_add(text: str, namespace: str = "opennms_opennms") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenNMS/opennms namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opennms_opennms_memory_search(query: str, namespace: str = "opennms_opennms", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenNMS/opennms notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opennms_opennms_get_info() -> dict:
    """Return OpenNMS/opennms integration info for discovery/registry."""
    return {
        "name": "OpenNMS/opennms",
        "repo": "https://github.com/OpenNMS/opennms",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENNMS_OPENNMS_AVAILABLE,
        "load_error": _OPENNMS_OPENNMS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opennms_opennms_available",
            "opennms_opennms_memory_add",
            "opennms_opennms_memory_search",
        ],
    }


__all__ = [
    "is_opennms_opennms_available",
    "opennms_opennms_memory_add",
    "opennms_opennms_memory_search",
    "opennms_opennms_get_info",
]

if _OPENNMS_OPENNMS_AVAILABLE:
    _logger.info("OpenNMS/opennms adapter configured")
else:
    _logger.debug("OpenNMS/opennms adapter not configured")
