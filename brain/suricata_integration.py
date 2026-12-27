"""Suricata integration for OKTIMAS.

Suricata (unverified) [435] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OISF/suricata

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SURICATA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SURICATA_ENDPOINT = _val
        break
_SURICATA_AVAILABLE = bool(_SURICATA_ENDPOINT)
_SURICATA_IMPORT_ERROR = None if _SURICATA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Suricata adapter"
)


_logger = logging.getLogger("oktimas.suricata")


def is_suricata_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SURICATA_AVAILABLE


def suricata_memory_add(text: str, namespace: str = "suricata") -> str:
    """Store a note in the OKTIMAS memory layer under the Suricata namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def suricata_memory_search(query: str, namespace: str = "suricata", k: int = 3) -> list:
    """Search OKTIMAS memory for Suricata notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def suricata_get_info() -> dict:
    """Return Suricata integration info for discovery/registry."""
    return {
        "name": "Suricata",
        "repo": "https://github.com/OISF/suricata",
        "license": "unverified",
        "kind": "adapter",
        "available": _SURICATA_AVAILABLE,
        "load_error": _SURICATA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_suricata_available",
            "suricata_memory_add",
            "suricata_memory_search",
        ],
    }


__all__ = [
    "is_suricata_available",
    "suricata_memory_add",
    "suricata_memory_search",
    "suricata_get_info",
]

if _SURICATA_AVAILABLE:
    _logger.info("Suricata adapter configured")
else:
    _logger.debug("Suricata adapter not configured")
