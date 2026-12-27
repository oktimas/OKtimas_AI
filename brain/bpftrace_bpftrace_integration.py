"""bpftrace/bpftrace integration for OKTIMAS.

bpftrace/bpftrace (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bpftrace/bpftrace

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BPFTRACE_BPFTRACE_URL',)
_BPFTRACE_BPFTRACE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BPFTRACE_BPFTRACE_ENDPOINT = _val
        break
_BPFTRACE_BPFTRACE_AVAILABLE = bool(_BPFTRACE_BPFTRACE_ENDPOINT)
_BPFTRACE_BPFTRACE_IMPORT_ERROR = None if _BPFTRACE_BPFTRACE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bpftrace/bpftrace adapter"
)


_logger = logging.getLogger("oktimas.bpftrace_bpftrace")


def is_bpftrace_bpftrace_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BPFTRACE_BPFTRACE_AVAILABLE


def bpftrace_bpftrace_memory_add(text: str, namespace: str = "bpftrace_bpftrace") -> str:
    """Store a note in the OKTIMAS memory layer under the bpftrace/bpftrace namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bpftrace_bpftrace_memory_search(query: str, namespace: str = "bpftrace_bpftrace", k: int = 3) -> list:
    """Search OKTIMAS memory for bpftrace/bpftrace notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bpftrace_bpftrace_get_info() -> dict:
    """Return bpftrace/bpftrace integration info for discovery/registry."""
    return {
        "name": "bpftrace/bpftrace",
        "repo": "https://github.com/bpftrace/bpftrace",
        "license": "unverified",
        "kind": "adapter",
        "available": _BPFTRACE_BPFTRACE_AVAILABLE,
        "load_error": _BPFTRACE_BPFTRACE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bpftrace_bpftrace_available",
            "bpftrace_bpftrace_memory_add",
            "bpftrace_bpftrace_memory_search",
        ],
    }


__all__ = [
    "is_bpftrace_bpftrace_available",
    "bpftrace_bpftrace_memory_add",
    "bpftrace_bpftrace_memory_search",
    "bpftrace_bpftrace_get_info",
]

if _BPFTRACE_BPFTRACE_AVAILABLE:
    _logger.info("bpftrace/bpftrace adapter configured")
else:
    _logger.debug("bpftrace/bpftrace adapter not configured")
