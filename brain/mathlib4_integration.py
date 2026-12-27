"""mathlib4 integration for OKTIMAS.

mathlib4 (unverified) [1053] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/leanprover-community/mathlib4

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MATHLIB4_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MATHLIB4_ENDPOINT = _val
        break
_MATHLIB4_AVAILABLE = bool(_MATHLIB4_ENDPOINT)
_MATHLIB4_IMPORT_ERROR = None if _MATHLIB4_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mathlib4 adapter"
)


_logger = logging.getLogger("oktimas.mathlib4")


def is_mathlib4_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MATHLIB4_AVAILABLE


def mathlib4_memory_add(text: str, namespace: str = "mathlib4") -> str:
    """Store a note in the OKTIMAS memory layer under the mathlib4 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mathlib4_memory_search(query: str, namespace: str = "mathlib4", k: int = 3) -> list:
    """Search OKTIMAS memory for mathlib4 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mathlib4_get_info() -> dict:
    """Return mathlib4 integration info for discovery/registry."""
    return {
        "name": "mathlib4",
        "repo": "https://github.com/leanprover-community/mathlib4",
        "license": "unverified",
        "kind": "adapter",
        "available": _MATHLIB4_AVAILABLE,
        "load_error": _MATHLIB4_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mathlib4_available",
            "mathlib4_memory_add",
            "mathlib4_memory_search",
        ],
    }


__all__ = [
    "is_mathlib4_available",
    "mathlib4_memory_add",
    "mathlib4_memory_search",
    "mathlib4_get_info",
]

if _MATHLIB4_AVAILABLE:
    _logger.info("mathlib4 adapter configured")
else:
    _logger.debug("mathlib4 adapter not configured")
