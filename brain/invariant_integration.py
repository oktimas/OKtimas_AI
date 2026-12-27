"""invariant integration for OKTIMAS.

invariant (unverified) [1464] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/invariantlabs-ai/invariant

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_INVARIANT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INVARIANT_ENDPOINT = _val
        break
_INVARIANT_AVAILABLE = bool(_INVARIANT_ENDPOINT)
_INVARIANT_IMPORT_ERROR = None if _INVARIANT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the invariant adapter"
)


_logger = logging.getLogger("oktimas.invariant")


def is_invariant_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INVARIANT_AVAILABLE


def invariant_memory_add(text: str, namespace: str = "invariant") -> str:
    """Store a note in the OKTIMAS memory layer under the invariant namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def invariant_memory_search(query: str, namespace: str = "invariant", k: int = 3) -> list:
    """Search OKTIMAS memory for invariant notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def invariant_get_info() -> dict:
    """Return invariant integration info for discovery/registry."""
    return {
        "name": "invariant",
        "repo": "https://github.com/invariantlabs-ai/invariant",
        "license": "unverified",
        "kind": "adapter",
        "available": _INVARIANT_AVAILABLE,
        "load_error": _INVARIANT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_invariant_available",
            "invariant_memory_add",
            "invariant_memory_search",
        ],
    }


__all__ = [
    "is_invariant_available",
    "invariant_memory_add",
    "invariant_memory_search",
    "invariant_get_info",
]

if _INVARIANT_AVAILABLE:
    _logger.info("invariant adapter configured")
else:
    _logger.debug("invariant adapter not configured")
