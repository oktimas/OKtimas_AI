"""cgrates/cgrates integration for OKTIMAS.

cgrates/cgrates (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cgrates/cgrates

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CGRATES_CGRATES_URL',)
_CGRATES_CGRATES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CGRATES_CGRATES_ENDPOINT = _val
        break
_CGRATES_CGRATES_AVAILABLE = bool(_CGRATES_CGRATES_ENDPOINT)
_CGRATES_CGRATES_IMPORT_ERROR = None if _CGRATES_CGRATES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cgrates/cgrates adapter"
)


_logger = logging.getLogger("oktimas.cgrates_cgrates")


def is_cgrates_cgrates_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CGRATES_CGRATES_AVAILABLE


def cgrates_cgrates_memory_add(text: str, namespace: str = "cgrates_cgrates") -> str:
    """Store a note in the OKTIMAS memory layer under the cgrates/cgrates namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cgrates_cgrates_memory_search(query: str, namespace: str = "cgrates_cgrates", k: int = 3) -> list:
    """Search OKTIMAS memory for cgrates/cgrates notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cgrates_cgrates_get_info() -> dict:
    """Return cgrates/cgrates integration info for discovery/registry."""
    return {
        "name": "cgrates/cgrates",
        "repo": "https://github.com/cgrates/cgrates",
        "license": "unverified",
        "kind": "adapter",
        "available": _CGRATES_CGRATES_AVAILABLE,
        "load_error": _CGRATES_CGRATES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cgrates_cgrates_available",
            "cgrates_cgrates_memory_add",
            "cgrates_cgrates_memory_search",
        ],
    }


__all__ = [
    "is_cgrates_cgrates_available",
    "cgrates_cgrates_memory_add",
    "cgrates_cgrates_memory_search",
    "cgrates_cgrates_get_info",
]

if _CGRATES_CGRATES_AVAILABLE:
    _logger.info("cgrates/cgrates adapter configured")
else:
    _logger.debug("cgrates/cgrates adapter not configured")
