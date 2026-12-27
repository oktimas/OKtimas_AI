"""Cisco-Talos/clamav integration for OKTIMAS.

Cisco-Talos/clamav (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Cisco-Talos/clamav

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CISCO_TALOS_CLAMAV_URL',)
_CISCO_TALOS_CLAMAV_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CISCO_TALOS_CLAMAV_ENDPOINT = _val
        break
_CISCO_TALOS_CLAMAV_AVAILABLE = bool(_CISCO_TALOS_CLAMAV_ENDPOINT)
_CISCO_TALOS_CLAMAV_IMPORT_ERROR = None if _CISCO_TALOS_CLAMAV_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Cisco-Talos/clamav adapter"
)


_logger = logging.getLogger("oktimas.cisco_talos_clamav")


def is_cisco_talos_clamav_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CISCO_TALOS_CLAMAV_AVAILABLE


def cisco_talos_clamav_memory_add(text: str, namespace: str = "cisco_talos_clamav") -> str:
    """Store a note in the OKTIMAS memory layer under the Cisco-Talos/clamav namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cisco_talos_clamav_memory_search(query: str, namespace: str = "cisco_talos_clamav", k: int = 3) -> list:
    """Search OKTIMAS memory for Cisco-Talos/clamav notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cisco_talos_clamav_get_info() -> dict:
    """Return Cisco-Talos/clamav integration info for discovery/registry."""
    return {
        "name": "Cisco-Talos/clamav",
        "repo": "https://github.com/Cisco-Talos/clamav",
        "license": "unverified",
        "kind": "adapter",
        "available": _CISCO_TALOS_CLAMAV_AVAILABLE,
        "load_error": _CISCO_TALOS_CLAMAV_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cisco_talos_clamav_available",
            "cisco_talos_clamav_memory_add",
            "cisco_talos_clamav_memory_search",
        ],
    }


__all__ = [
    "is_cisco_talos_clamav_available",
    "cisco_talos_clamav_memory_add",
    "cisco_talos_clamav_memory_search",
    "cisco_talos_clamav_get_info",
]

if _CISCO_TALOS_CLAMAV_AVAILABLE:
    _logger.info("Cisco-Talos/clamav adapter configured")
else:
    _logger.debug("Cisco-Talos/clamav adapter not configured")
