"""c-h-david/rapid integration for OKTIMAS.

c-h-david/rapid (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/c-h-david/rapid

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('C_H_DAVID_RAPID_URL',)
_C_H_DAVID_RAPID_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _C_H_DAVID_RAPID_ENDPOINT = _val
        break
_C_H_DAVID_RAPID_AVAILABLE = bool(_C_H_DAVID_RAPID_ENDPOINT)
_C_H_DAVID_RAPID_IMPORT_ERROR = None if _C_H_DAVID_RAPID_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the c-h-david/rapid adapter"
)


_logger = logging.getLogger("oktimas.c_h_david_rapid")


def is_c_h_david_rapid_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _C_H_DAVID_RAPID_AVAILABLE


def c_h_david_rapid_memory_add(text: str, namespace: str = "c_h_david_rapid") -> str:
    """Store a note in the OKTIMAS memory layer under the c-h-david/rapid namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def c_h_david_rapid_memory_search(query: str, namespace: str = "c_h_david_rapid", k: int = 3) -> list:
    """Search OKTIMAS memory for c-h-david/rapid notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def c_h_david_rapid_get_info() -> dict:
    """Return c-h-david/rapid integration info for discovery/registry."""
    return {
        "name": "c-h-david/rapid",
        "repo": "https://github.com/c-h-david/rapid",
        "license": "unverified",
        "kind": "adapter",
        "available": _C_H_DAVID_RAPID_AVAILABLE,
        "load_error": _C_H_DAVID_RAPID_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_c_h_david_rapid_available",
            "c_h_david_rapid_memory_add",
            "c_h_david_rapid_memory_search",
        ],
    }


__all__ = [
    "is_c_h_david_rapid_available",
    "c_h_david_rapid_memory_add",
    "c_h_david_rapid_memory_search",
    "c_h_david_rapid_get_info",
]

if _C_H_DAVID_RAPID_AVAILABLE:
    _logger.info("c-h-david/rapid adapter configured")
else:
    _logger.debug("c-h-david/rapid adapter not configured")
