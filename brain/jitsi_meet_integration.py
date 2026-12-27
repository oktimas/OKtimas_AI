"""Jitsi Meet integration for OKTIMAS.

Jitsi Meet (unverified) [695] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jitsi/jitsi-meet

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_JITSI_MEET_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JITSI_MEET_ENDPOINT = _val
        break
_JITSI_MEET_AVAILABLE = bool(_JITSI_MEET_ENDPOINT)
_JITSI_MEET_IMPORT_ERROR = None if _JITSI_MEET_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Jitsi Meet adapter"
)


_logger = logging.getLogger("oktimas.jitsi_meet")


def is_jitsi_meet_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JITSI_MEET_AVAILABLE


def jitsi_meet_memory_add(text: str, namespace: str = "jitsi_meet") -> str:
    """Store a note in the OKTIMAS memory layer under the Jitsi Meet namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jitsi_meet_memory_search(query: str, namespace: str = "jitsi_meet", k: int = 3) -> list:
    """Search OKTIMAS memory for Jitsi Meet notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jitsi_meet_get_info() -> dict:
    """Return Jitsi Meet integration info for discovery/registry."""
    return {
        "name": "Jitsi Meet",
        "repo": "https://github.com/jitsi/jitsi-meet",
        "license": "unverified",
        "kind": "adapter",
        "available": _JITSI_MEET_AVAILABLE,
        "load_error": _JITSI_MEET_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jitsi_meet_available",
            "jitsi_meet_memory_add",
            "jitsi_meet_memory_search",
        ],
    }


__all__ = [
    "is_jitsi_meet_available",
    "jitsi_meet_memory_add",
    "jitsi_meet_memory_search",
    "jitsi_meet_get_info",
]

if _JITSI_MEET_AVAILABLE:
    _logger.info("Jitsi Meet adapter configured")
else:
    _logger.debug("Jitsi Meet adapter not configured")
