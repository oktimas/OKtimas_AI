"""DPDK/dpdk integration for OKTIMAS.

DPDK/dpdk (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/DPDK/dpdk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DPDK_DPDK_URL',)
_DPDK_DPDK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DPDK_DPDK_ENDPOINT = _val
        break
_DPDK_DPDK_AVAILABLE = bool(_DPDK_DPDK_ENDPOINT)
_DPDK_DPDK_IMPORT_ERROR = None if _DPDK_DPDK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DPDK/dpdk adapter"
)


_logger = logging.getLogger("oktimas.dpdk_dpdk")


def is_dpdk_dpdk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DPDK_DPDK_AVAILABLE


def dpdk_dpdk_memory_add(text: str, namespace: str = "dpdk_dpdk") -> str:
    """Store a note in the OKTIMAS memory layer under the DPDK/dpdk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dpdk_dpdk_memory_search(query: str, namespace: str = "dpdk_dpdk", k: int = 3) -> list:
    """Search OKTIMAS memory for DPDK/dpdk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dpdk_dpdk_get_info() -> dict:
    """Return DPDK/dpdk integration info for discovery/registry."""
    return {
        "name": "DPDK/dpdk",
        "repo": "https://github.com/DPDK/dpdk",
        "license": "unverified",
        "kind": "adapter",
        "available": _DPDK_DPDK_AVAILABLE,
        "load_error": _DPDK_DPDK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dpdk_dpdk_available",
            "dpdk_dpdk_memory_add",
            "dpdk_dpdk_memory_search",
        ],
    }


__all__ = [
    "is_dpdk_dpdk_available",
    "dpdk_dpdk_memory_add",
    "dpdk_dpdk_memory_search",
    "dpdk_dpdk_get_info",
]

if _DPDK_DPDK_AVAILABLE:
    _logger.info("DPDK/dpdk adapter configured")
else:
    _logger.debug("DPDK/dpdk adapter not configured")
