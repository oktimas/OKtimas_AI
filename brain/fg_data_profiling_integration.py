"""fg-data-profiling integration for OKTIMAS.

fg-data-profiling (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Data-Centric-AI-Community/fg-data-profiling

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FG_DATA_PROFILING_URL',)
_FG_DATA_PROFILING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FG_DATA_PROFILING_ENDPOINT = _val
        break
_FG_DATA_PROFILING_AVAILABLE = bool(_FG_DATA_PROFILING_ENDPOINT)
_FG_DATA_PROFILING_IMPORT_ERROR = None if _FG_DATA_PROFILING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the fg-data-profiling adapter"
)


_logger = logging.getLogger("oktimas.fg_data_profiling")


def is_fg_data_profiling_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FG_DATA_PROFILING_AVAILABLE


def fg_data_profiling_memory_add(text: str, namespace: str = "fg_data_profiling") -> str:
    """Store a note in the OKTIMAS memory layer under the fg-data-profiling namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fg_data_profiling_memory_search(query: str, namespace: str = "fg_data_profiling", k: int = 3) -> list:
    """Search OKTIMAS memory for fg-data-profiling notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fg_data_profiling_get_info() -> dict:
    """Return fg-data-profiling integration info for discovery/registry."""
    return {
        "name": "fg-data-profiling",
        "repo": "https://github.com/Data-Centric-AI-Community/fg-data-profiling",
        "license": "unverified",
        "kind": "adapter",
        "available": _FG_DATA_PROFILING_AVAILABLE,
        "load_error": _FG_DATA_PROFILING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fg_data_profiling_available",
            "fg_data_profiling_memory_add",
            "fg_data_profiling_memory_search",
        ],
    }


__all__ = [
    "is_fg_data_profiling_available",
    "fg_data_profiling_memory_add",
    "fg_data_profiling_memory_search",
    "fg_data_profiling_get_info",
]

if _FG_DATA_PROFILING_AVAILABLE:
    _logger.info("fg-data-profiling adapter configured")
else:
    _logger.debug("fg-data-profiling adapter not configured")
