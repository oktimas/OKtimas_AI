"""bitfireAT/icsx5 integration for OKTIMAS.

bitfireAT/icsx5 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bitfireAT/icsx5

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BITFIREAT_ICSX5_URL',)
_BITFIREAT_ICSX5_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BITFIREAT_ICSX5_ENDPOINT = _val
        break
_BITFIREAT_ICSX5_AVAILABLE = bool(_BITFIREAT_ICSX5_ENDPOINT)
_BITFIREAT_ICSX5_IMPORT_ERROR = None if _BITFIREAT_ICSX5_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bitfireAT/icsx5 adapter"
)


_logger = logging.getLogger("oktimas.bitfireat_icsx5")


def is_bitfireat_icsx5_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BITFIREAT_ICSX5_AVAILABLE


def bitfireat_icsx5_memory_add(text: str, namespace: str = "bitfireat_icsx5") -> str:
    """Store a note in the OKTIMAS memory layer under the bitfireAT/icsx5 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bitfireat_icsx5_memory_search(query: str, namespace: str = "bitfireat_icsx5", k: int = 3) -> list:
    """Search OKTIMAS memory for bitfireAT/icsx5 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bitfireat_icsx5_get_info() -> dict:
    """Return bitfireAT/icsx5 integration info for discovery/registry."""
    return {
        "name": "bitfireAT/icsx5",
        "repo": "https://github.com/bitfireAT/icsx5",
        "license": "unverified",
        "kind": "adapter",
        "available": _BITFIREAT_ICSX5_AVAILABLE,
        "load_error": _BITFIREAT_ICSX5_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bitfireat_icsx5_available",
            "bitfireat_icsx5_memory_add",
            "bitfireat_icsx5_memory_search",
        ],
    }


__all__ = [
    "is_bitfireat_icsx5_available",
    "bitfireat_icsx5_memory_add",
    "bitfireat_icsx5_memory_search",
    "bitfireat_icsx5_get_info",
]

if _BITFIREAT_ICSX5_AVAILABLE:
    _logger.info("bitfireAT/icsx5 adapter configured")
else:
    _logger.debug("bitfireAT/icsx5 adapter not configured")
