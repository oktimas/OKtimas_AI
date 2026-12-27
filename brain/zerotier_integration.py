"""ZeroTier integration for OKTIMAS.

ZeroTier (unverified) [270] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zerotier/ZeroTierOne

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ZEROTIER_URL',)
_ZEROTIER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZEROTIER_ENDPOINT = _val
        break
_ZEROTIER_AVAILABLE = bool(_ZEROTIER_ENDPOINT)
_ZEROTIER_IMPORT_ERROR = None if _ZEROTIER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ZeroTier adapter"
)


_logger = logging.getLogger("oktimas.zerotier")


def is_zerotier_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZEROTIER_AVAILABLE


def zerotier_memory_add(text: str, namespace: str = "zerotier") -> str:
    """Store a note in the OKTIMAS memory layer under the ZeroTier namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zerotier_memory_search(query: str, namespace: str = "zerotier", k: int = 3) -> list:
    """Search OKTIMAS memory for ZeroTier notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zerotier_get_info() -> dict:
    """Return ZeroTier integration info for discovery/registry."""
    return {
        "name": "ZeroTier",
        "repo": "https://github.com/zerotier/ZeroTierOne",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZEROTIER_AVAILABLE,
        "load_error": _ZEROTIER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zerotier_available",
            "zerotier_memory_add",
            "zerotier_memory_search",
        ],
    }


__all__ = [
    "is_zerotier_available",
    "zerotier_memory_add",
    "zerotier_memory_search",
    "zerotier_get_info",
]

if _ZEROTIER_AVAILABLE:
    _logger.info("ZeroTier adapter configured")
else:
    _logger.debug("ZeroTier adapter not configured")
