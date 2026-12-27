"""MMMU integration for OKTIMAS.

MMMU (unverified) [91] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/MMMU-Benchmark/MMMU

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MMMU_URL',)
_MMMU_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MMMU_ENDPOINT = _val
        break
_MMMU_AVAILABLE = bool(_MMMU_ENDPOINT)
_MMMU_IMPORT_ERROR = None if _MMMU_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MMMU adapter"
)


_logger = logging.getLogger("oktimas.mmmu")


def is_mmmu_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MMMU_AVAILABLE


def mmmu_memory_add(text: str, namespace: str = "mmmu") -> str:
    """Store a note in the OKTIMAS memory layer under the MMMU namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mmmu_memory_search(query: str, namespace: str = "mmmu", k: int = 3) -> list:
    """Search OKTIMAS memory for MMMU notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mmmu_get_info() -> dict:
    """Return MMMU integration info for discovery/registry."""
    return {
        "name": "MMMU",
        "repo": "https://github.com/MMMU-Benchmark/MMMU",
        "license": "unverified",
        "kind": "adapter",
        "available": _MMMU_AVAILABLE,
        "load_error": _MMMU_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mmmu_available",
            "mmmu_memory_add",
            "mmmu_memory_search",
        ],
    }


__all__ = [
    "is_mmmu_available",
    "mmmu_memory_add",
    "mmmu_memory_search",
    "mmmu_get_info",
]

if _MMMU_AVAILABLE:
    _logger.info("MMMU adapter configured")
else:
    _logger.debug("MMMU adapter not configured")
