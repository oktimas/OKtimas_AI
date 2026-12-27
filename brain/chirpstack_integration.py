"""ChirpStack integration for OKTIMAS.

ChirpStack (unverified) [798] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/chirpstack/chirpstack

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CHIRPSTACK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHIRPSTACK_ENDPOINT = _val
        break
_CHIRPSTACK_AVAILABLE = bool(_CHIRPSTACK_ENDPOINT)
_CHIRPSTACK_IMPORT_ERROR = None if _CHIRPSTACK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ChirpStack adapter"
)


_logger = logging.getLogger("oktimas.chirpstack")


def is_chirpstack_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHIRPSTACK_AVAILABLE


def chirpstack_memory_add(text: str, namespace: str = "chirpstack") -> str:
    """Store a note in the OKTIMAS memory layer under the ChirpStack namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chirpstack_memory_search(query: str, namespace: str = "chirpstack", k: int = 3) -> list:
    """Search OKTIMAS memory for ChirpStack notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chirpstack_get_info() -> dict:
    """Return ChirpStack integration info for discovery/registry."""
    return {
        "name": "ChirpStack",
        "repo": "https://github.com/chirpstack/chirpstack",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHIRPSTACK_AVAILABLE,
        "load_error": _CHIRPSTACK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chirpstack_available",
            "chirpstack_memory_add",
            "chirpstack_memory_search",
        ],
    }


__all__ = [
    "is_chirpstack_available",
    "chirpstack_memory_add",
    "chirpstack_memory_search",
    "chirpstack_get_info",
]

if _CHIRPSTACK_AVAILABLE:
    _logger.info("ChirpStack adapter configured")
else:
    _logger.debug("ChirpStack adapter not configured")
