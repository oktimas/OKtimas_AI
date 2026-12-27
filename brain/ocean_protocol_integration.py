"""Ocean Protocol integration for OKTIMAS.

Ocean Protocol (unverified) [412] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/oceanprotocol/ocean.py

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OCEAN_PROTOCOL_URL',)
_OCEAN_PROTOCOL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OCEAN_PROTOCOL_ENDPOINT = _val
        break
_OCEAN_PROTOCOL_AVAILABLE = bool(_OCEAN_PROTOCOL_ENDPOINT)
_OCEAN_PROTOCOL_IMPORT_ERROR = None if _OCEAN_PROTOCOL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Ocean Protocol adapter"
)


_logger = logging.getLogger("oktimas.ocean_protocol")


def is_ocean_protocol_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OCEAN_PROTOCOL_AVAILABLE


def ocean_protocol_memory_add(text: str, namespace: str = "ocean_protocol") -> str:
    """Store a note in the OKTIMAS memory layer under the Ocean Protocol namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ocean_protocol_memory_search(query: str, namespace: str = "ocean_protocol", k: int = 3) -> list:
    """Search OKTIMAS memory for Ocean Protocol notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ocean_protocol_get_info() -> dict:
    """Return Ocean Protocol integration info for discovery/registry."""
    return {
        "name": "Ocean Protocol",
        "repo": "https://github.com/oceanprotocol/ocean.py",
        "license": "unverified",
        "kind": "adapter",
        "available": _OCEAN_PROTOCOL_AVAILABLE,
        "load_error": _OCEAN_PROTOCOL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ocean_protocol_available",
            "ocean_protocol_memory_add",
            "ocean_protocol_memory_search",
        ],
    }


__all__ = [
    "is_ocean_protocol_available",
    "ocean_protocol_memory_add",
    "ocean_protocol_memory_search",
    "ocean_protocol_get_info",
]

if _OCEAN_PROTOCOL_AVAILABLE:
    _logger.info("Ocean Protocol adapter configured")
else:
    _logger.debug("Ocean Protocol adapter not configured")
