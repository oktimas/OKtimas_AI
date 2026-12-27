"""bitfireAT/davx5-ose integration for OKTIMAS.

bitfireAT/davx5-ose (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bitfireAT/davx5-ose

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BITFIREAT_DAVX5_OSE_URL',)
_BITFIREAT_DAVX5_OSE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BITFIREAT_DAVX5_OSE_ENDPOINT = _val
        break
_BITFIREAT_DAVX5_OSE_AVAILABLE = bool(_BITFIREAT_DAVX5_OSE_ENDPOINT)
_BITFIREAT_DAVX5_OSE_IMPORT_ERROR = None if _BITFIREAT_DAVX5_OSE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bitfireAT/davx5-ose adapter"
)


_logger = logging.getLogger("oktimas.bitfireat_davx5_ose")


def is_bitfireat_davx5_ose_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BITFIREAT_DAVX5_OSE_AVAILABLE


def bitfireat_davx5_ose_memory_add(text: str, namespace: str = "bitfireat_davx5_ose") -> str:
    """Store a note in the OKTIMAS memory layer under the bitfireAT/davx5-ose namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bitfireat_davx5_ose_memory_search(query: str, namespace: str = "bitfireat_davx5_ose", k: int = 3) -> list:
    """Search OKTIMAS memory for bitfireAT/davx5-ose notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bitfireat_davx5_ose_get_info() -> dict:
    """Return bitfireAT/davx5-ose integration info for discovery/registry."""
    return {
        "name": "bitfireAT/davx5-ose",
        "repo": "https://github.com/bitfireAT/davx5-ose",
        "license": "unverified",
        "kind": "adapter",
        "available": _BITFIREAT_DAVX5_OSE_AVAILABLE,
        "load_error": _BITFIREAT_DAVX5_OSE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bitfireat_davx5_ose_available",
            "bitfireat_davx5_ose_memory_add",
            "bitfireat_davx5_ose_memory_search",
        ],
    }


__all__ = [
    "is_bitfireat_davx5_ose_available",
    "bitfireat_davx5_ose_memory_add",
    "bitfireat_davx5_ose_memory_search",
    "bitfireat_davx5_ose_get_info",
]

if _BITFIREAT_DAVX5_OSE_AVAILABLE:
    _logger.info("bitfireAT/davx5-ose adapter configured")
else:
    _logger.debug("bitfireAT/davx5-ose adapter not configured")
