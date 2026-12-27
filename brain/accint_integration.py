"""AccInt integration for OKTIMAS.

AccInt (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/islamm5995/voice-accintent2.0

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ACCINT_URL',)
_ACCINT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ACCINT_ENDPOINT = _val
        break
_ACCINT_AVAILABLE = bool(_ACCINT_ENDPOINT)
_ACCINT_IMPORT_ERROR = None if _ACCINT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AccInt adapter"
)


_logger = logging.getLogger("oktimas.accint")


def is_accint_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ACCINT_AVAILABLE


def accint_memory_add(text: str, namespace: str = "accint") -> str:
    """Store a note in the OKTIMAS memory layer under the AccInt namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def accint_memory_search(query: str, namespace: str = "accint", k: int = 3) -> list:
    """Search OKTIMAS memory for AccInt notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def accint_get_info() -> dict:
    """Return AccInt integration info for discovery/registry."""
    return {
        "name": "AccInt",
        "repo": "https://github.com/islamm5995/voice-accintent2.0",
        "license": "unverified",
        "kind": "adapter",
        "available": _ACCINT_AVAILABLE,
        "load_error": _ACCINT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_accint_available",
            "accint_memory_add",
            "accint_memory_search",
        ],
    }


__all__ = [
    "is_accint_available",
    "accint_memory_add",
    "accint_memory_search",
    "accint_get_info",
]

if _ACCINT_AVAILABLE:
    _logger.info("AccInt adapter configured")
else:
    _logger.debug("AccInt adapter not configured")
