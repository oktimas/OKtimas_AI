"""DSBench integration for OKTIMAS.

DSBench (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/liqiangjing/dsbench

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DSBENCH_URL',)
_DSBENCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DSBENCH_ENDPOINT = _val
        break
_DSBENCH_AVAILABLE = bool(_DSBENCH_ENDPOINT)
_DSBENCH_IMPORT_ERROR = None if _DSBENCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DSBench adapter"
)


_logger = logging.getLogger("oktimas.dsbench")


def is_dsbench_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DSBENCH_AVAILABLE


def dsbench_memory_add(text: str, namespace: str = "dsbench") -> str:
    """Store a note in the OKTIMAS memory layer under the DSBench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dsbench_memory_search(query: str, namespace: str = "dsbench", k: int = 3) -> list:
    """Search OKTIMAS memory for DSBench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dsbench_get_info() -> dict:
    """Return DSBench integration info for discovery/registry."""
    return {
        "name": "DSBench",
        "repo": "https://github.com/liqiangjing/dsbench",
        "license": "unverified",
        "kind": "adapter",
        "available": _DSBENCH_AVAILABLE,
        "load_error": _DSBENCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dsbench_available",
            "dsbench_memory_add",
            "dsbench_memory_search",
        ],
    }


__all__ = [
    "is_dsbench_available",
    "dsbench_memory_add",
    "dsbench_memory_search",
    "dsbench_get_info",
]

if _DSBENCH_AVAILABLE:
    _logger.info("DSBench adapter configured")
else:
    _logger.debug("DSBench adapter not configured")
