"""BlueWallet/BlueWallet integration for OKTIMAS.

BlueWallet/BlueWallet (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/BlueWallet/BlueWallet

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BLUEWALLET_BLUEWALLET_URL',)
_BLUEWALLET_BLUEWALLET_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BLUEWALLET_BLUEWALLET_ENDPOINT = _val
        break
_BLUEWALLET_BLUEWALLET_AVAILABLE = bool(_BLUEWALLET_BLUEWALLET_ENDPOINT)
_BLUEWALLET_BLUEWALLET_IMPORT_ERROR = None if _BLUEWALLET_BLUEWALLET_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BlueWallet/BlueWallet adapter"
)


_logger = logging.getLogger("oktimas.bluewallet_bluewallet")


def is_bluewallet_bluewallet_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BLUEWALLET_BLUEWALLET_AVAILABLE


def bluewallet_bluewallet_memory_add(text: str, namespace: str = "bluewallet_bluewallet") -> str:
    """Store a note in the OKTIMAS memory layer under the BlueWallet/BlueWallet namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bluewallet_bluewallet_memory_search(query: str, namespace: str = "bluewallet_bluewallet", k: int = 3) -> list:
    """Search OKTIMAS memory for BlueWallet/BlueWallet notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bluewallet_bluewallet_get_info() -> dict:
    """Return BlueWallet/BlueWallet integration info for discovery/registry."""
    return {
        "name": "BlueWallet/BlueWallet",
        "repo": "https://github.com/BlueWallet/BlueWallet",
        "license": "unverified",
        "kind": "adapter",
        "available": _BLUEWALLET_BLUEWALLET_AVAILABLE,
        "load_error": _BLUEWALLET_BLUEWALLET_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bluewallet_bluewallet_available",
            "bluewallet_bluewallet_memory_add",
            "bluewallet_bluewallet_memory_search",
        ],
    }


__all__ = [
    "is_bluewallet_bluewallet_available",
    "bluewallet_bluewallet_memory_add",
    "bluewallet_bluewallet_memory_search",
    "bluewallet_bluewallet_get_info",
]

if _BLUEWALLET_BLUEWALLET_AVAILABLE:
    _logger.info("BlueWallet/BlueWallet adapter configured")
else:
    _logger.debug("BlueWallet/BlueWallet adapter not configured")
