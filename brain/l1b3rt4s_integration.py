"""L1B3RT4S integration for OKTIMAS.

L1B3RT4S (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/elder-plinius/L1B3RT4S

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('L1B3RT4S_URL',)
_L1B3RT4S_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _L1B3RT4S_ENDPOINT = _val
        break
_L1B3RT4S_AVAILABLE = bool(_L1B3RT4S_ENDPOINT)
_L1B3RT4S_IMPORT_ERROR = None if _L1B3RT4S_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the L1B3RT4S adapter"
)


_logger = logging.getLogger("oktimas.l1b3rt4s")


def is_l1b3rt4s_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _L1B3RT4S_AVAILABLE


def l1b3rt4s_memory_add(text: str, namespace: str = "l1b3rt4s") -> str:
    """Store a note in the OKTIMAS memory layer under the L1B3RT4S namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def l1b3rt4s_memory_search(query: str, namespace: str = "l1b3rt4s", k: int = 3) -> list:
    """Search OKTIMAS memory for L1B3RT4S notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def l1b3rt4s_get_info() -> dict:
    """Return L1B3RT4S integration info for discovery/registry."""
    return {
        "name": "L1B3RT4S",
        "repo": "https://github.com/elder-plinius/L1B3RT4S",
        "license": "unverified",
        "kind": "adapter",
        "available": _L1B3RT4S_AVAILABLE,
        "load_error": _L1B3RT4S_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_l1b3rt4s_available",
            "l1b3rt4s_memory_add",
            "l1b3rt4s_memory_search",
        ],
    }


__all__ = [
    "is_l1b3rt4s_available",
    "l1b3rt4s_memory_add",
    "l1b3rt4s_memory_search",
    "l1b3rt4s_get_info",
]

if _L1B3RT4S_AVAILABLE:
    _logger.info("L1B3RT4S adapter configured")
else:
    _logger.debug("L1B3RT4S adapter not configured")
