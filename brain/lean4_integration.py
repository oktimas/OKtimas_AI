"""Lean 4 integration for OKTIMAS.

Lean 4 (unverified) [1052] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/leanprover/lean4

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_LEAN4_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LEAN4_ENDPOINT = _val
        break
_LEAN4_AVAILABLE = bool(_LEAN4_ENDPOINT)
_LEAN4_IMPORT_ERROR = None if _LEAN4_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Lean 4 adapter"
)


_logger = logging.getLogger("oktimas.lean4")


def is_lean4_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LEAN4_AVAILABLE


def lean4_memory_add(text: str, namespace: str = "lean4") -> str:
    """Store a note in the OKTIMAS memory layer under the Lean 4 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lean4_memory_search(query: str, namespace: str = "lean4", k: int = 3) -> list:
    """Search OKTIMAS memory for Lean 4 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lean4_get_info() -> dict:
    """Return Lean 4 integration info for discovery/registry."""
    return {
        "name": "Lean 4",
        "repo": "https://github.com/leanprover/lean4",
        "license": "unverified",
        "kind": "adapter",
        "available": _LEAN4_AVAILABLE,
        "load_error": _LEAN4_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lean4_available",
            "lean4_memory_add",
            "lean4_memory_search",
        ],
    }


__all__ = [
    "is_lean4_available",
    "lean4_memory_add",
    "lean4_memory_search",
    "lean4_get_info",
]

if _LEAN4_AVAILABLE:
    _logger.info("Lean 4 adapter configured")
else:
    _logger.debug("Lean 4 adapter not configured")
