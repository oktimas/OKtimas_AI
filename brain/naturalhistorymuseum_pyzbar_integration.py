"""NaturalHistoryMuseum/pyzbar integration for OKTIMAS.

NaturalHistoryMuseum/pyzbar (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NaturalHistoryMuseum/pyzbar

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NATURALHISTORYMUSEUM_PYZBAR_URL',)
_NATURALHISTORYMUSEUM_PYZBAR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NATURALHISTORYMUSEUM_PYZBAR_ENDPOINT = _val
        break
_NATURALHISTORYMUSEUM_PYZBAR_AVAILABLE = bool(_NATURALHISTORYMUSEUM_PYZBAR_ENDPOINT)
_NATURALHISTORYMUSEUM_PYZBAR_IMPORT_ERROR = None if _NATURALHISTORYMUSEUM_PYZBAR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NaturalHistoryMuseum/pyzbar adapter"
)


_logger = logging.getLogger("oktimas.naturalhistorymuseum_pyzbar")


def is_naturalhistorymuseum_pyzbar_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NATURALHISTORYMUSEUM_PYZBAR_AVAILABLE


def naturalhistorymuseum_pyzbar_memory_add(text: str, namespace: str = "naturalhistorymuseum_pyzbar") -> str:
    """Store a note in the OKTIMAS memory layer under the NaturalHistoryMuseum/pyzbar namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def naturalhistorymuseum_pyzbar_memory_search(query: str, namespace: str = "naturalhistorymuseum_pyzbar", k: int = 3) -> list:
    """Search OKTIMAS memory for NaturalHistoryMuseum/pyzbar notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def naturalhistorymuseum_pyzbar_get_info() -> dict:
    """Return NaturalHistoryMuseum/pyzbar integration info for discovery/registry."""
    return {
        "name": "NaturalHistoryMuseum/pyzbar",
        "repo": "https://github.com/NaturalHistoryMuseum/pyzbar",
        "license": "unverified",
        "kind": "adapter",
        "available": _NATURALHISTORYMUSEUM_PYZBAR_AVAILABLE,
        "load_error": _NATURALHISTORYMUSEUM_PYZBAR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_naturalhistorymuseum_pyzbar_available",
            "naturalhistorymuseum_pyzbar_memory_add",
            "naturalhistorymuseum_pyzbar_memory_search",
        ],
    }


__all__ = [
    "is_naturalhistorymuseum_pyzbar_available",
    "naturalhistorymuseum_pyzbar_memory_add",
    "naturalhistorymuseum_pyzbar_memory_search",
    "naturalhistorymuseum_pyzbar_get_info",
]

if _NATURALHISTORYMUSEUM_PYZBAR_AVAILABLE:
    _logger.info("NaturalHistoryMuseum/pyzbar adapter configured")
else:
    _logger.debug("NaturalHistoryMuseum/pyzbar adapter not configured")
