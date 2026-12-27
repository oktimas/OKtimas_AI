"""abinit/abinit integration for OKTIMAS.

abinit/abinit (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/abinit/abinit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ABINIT_ABINIT_URL',)
_ABINIT_ABINIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ABINIT_ABINIT_ENDPOINT = _val
        break
_ABINIT_ABINIT_AVAILABLE = bool(_ABINIT_ABINIT_ENDPOINT)
_ABINIT_ABINIT_IMPORT_ERROR = None if _ABINIT_ABINIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the abinit/abinit adapter"
)


_logger = logging.getLogger("oktimas.abinit_abinit")


def is_abinit_abinit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ABINIT_ABINIT_AVAILABLE


def abinit_abinit_memory_add(text: str, namespace: str = "abinit_abinit") -> str:
    """Store a note in the OKTIMAS memory layer under the abinit/abinit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def abinit_abinit_memory_search(query: str, namespace: str = "abinit_abinit", k: int = 3) -> list:
    """Search OKTIMAS memory for abinit/abinit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def abinit_abinit_get_info() -> dict:
    """Return abinit/abinit integration info for discovery/registry."""
    return {
        "name": "abinit/abinit",
        "repo": "https://github.com/abinit/abinit",
        "license": "unverified",
        "kind": "adapter",
        "available": _ABINIT_ABINIT_AVAILABLE,
        "load_error": _ABINIT_ABINIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_abinit_abinit_available",
            "abinit_abinit_memory_add",
            "abinit_abinit_memory_search",
        ],
    }


__all__ = [
    "is_abinit_abinit_available",
    "abinit_abinit_memory_add",
    "abinit_abinit_memory_search",
    "abinit_abinit_get_info",
]

if _ABINIT_ABINIT_AVAILABLE:
    _logger.info("abinit/abinit adapter configured")
else:
    _logger.debug("abinit/abinit adapter not configured")
