"""seisbench/seisbench integration for OKTIMAS.

seisbench/seisbench (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/seisbench/seisbench

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SEISBENCH_SEISBENCH_URL',)
_SEISBENCH_SEISBENCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SEISBENCH_SEISBENCH_ENDPOINT = _val
        break
_SEISBENCH_SEISBENCH_AVAILABLE = bool(_SEISBENCH_SEISBENCH_ENDPOINT)
_SEISBENCH_SEISBENCH_IMPORT_ERROR = None if _SEISBENCH_SEISBENCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the seisbench/seisbench adapter"
)


_logger = logging.getLogger("oktimas.seisbench_seisbench")


def is_seisbench_seisbench_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SEISBENCH_SEISBENCH_AVAILABLE


def seisbench_seisbench_memory_add(text: str, namespace: str = "seisbench_seisbench") -> str:
    """Store a note in the OKTIMAS memory layer under the seisbench/seisbench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def seisbench_seisbench_memory_search(query: str, namespace: str = "seisbench_seisbench", k: int = 3) -> list:
    """Search OKTIMAS memory for seisbench/seisbench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def seisbench_seisbench_get_info() -> dict:
    """Return seisbench/seisbench integration info for discovery/registry."""
    return {
        "name": "seisbench/seisbench",
        "repo": "https://github.com/seisbench/seisbench",
        "license": "unverified",
        "kind": "adapter",
        "available": _SEISBENCH_SEISBENCH_AVAILABLE,
        "load_error": _SEISBENCH_SEISBENCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_seisbench_seisbench_available",
            "seisbench_seisbench_memory_add",
            "seisbench_seisbench_memory_search",
        ],
    }


__all__ = [
    "is_seisbench_seisbench_available",
    "seisbench_seisbench_memory_add",
    "seisbench_seisbench_memory_search",
    "seisbench_seisbench_get_info",
]

if _SEISBENCH_SEISBENCH_AVAILABLE:
    _logger.info("seisbench/seisbench adapter configured")
else:
    _logger.debug("seisbench/seisbench adapter not configured")
