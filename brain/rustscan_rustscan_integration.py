"""RustScan/RustScan integration for OKTIMAS.

RustScan/RustScan (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/RustScan/RustScan

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RUSTSCAN_RUSTSCAN_URL',)
_RUSTSCAN_RUSTSCAN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RUSTSCAN_RUSTSCAN_ENDPOINT = _val
        break
_RUSTSCAN_RUSTSCAN_AVAILABLE = bool(_RUSTSCAN_RUSTSCAN_ENDPOINT)
_RUSTSCAN_RUSTSCAN_IMPORT_ERROR = None if _RUSTSCAN_RUSTSCAN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RustScan/RustScan adapter"
)


_logger = logging.getLogger("oktimas.rustscan_rustscan")


def is_rustscan_rustscan_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RUSTSCAN_RUSTSCAN_AVAILABLE


def rustscan_rustscan_memory_add(text: str, namespace: str = "rustscan_rustscan") -> str:
    """Store a note in the OKTIMAS memory layer under the RustScan/RustScan namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rustscan_rustscan_memory_search(query: str, namespace: str = "rustscan_rustscan", k: int = 3) -> list:
    """Search OKTIMAS memory for RustScan/RustScan notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rustscan_rustscan_get_info() -> dict:
    """Return RustScan/RustScan integration info for discovery/registry."""
    return {
        "name": "RustScan/RustScan",
        "repo": "https://github.com/RustScan/RustScan",
        "license": "unverified",
        "kind": "adapter",
        "available": _RUSTSCAN_RUSTSCAN_AVAILABLE,
        "load_error": _RUSTSCAN_RUSTSCAN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rustscan_rustscan_available",
            "rustscan_rustscan_memory_add",
            "rustscan_rustscan_memory_search",
        ],
    }


__all__ = [
    "is_rustscan_rustscan_available",
    "rustscan_rustscan_memory_add",
    "rustscan_rustscan_memory_search",
    "rustscan_rustscan_get_info",
]

if _RUSTSCAN_RUSTSCAN_AVAILABLE:
    _logger.info("RustScan/RustScan adapter configured")
else:
    _logger.debug("RustScan/RustScan adapter not configured")
