"""pluely integration for OKTIMAS.

pluely (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/iamsrikanthnani/pluely

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PLUELY_URL',)
_PLUELY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PLUELY_ENDPOINT = _val
        break
_PLUELY_AVAILABLE = bool(_PLUELY_ENDPOINT)
_PLUELY_IMPORT_ERROR = None if _PLUELY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pluely adapter"
)


_logger = logging.getLogger("oktimas.pluely")


def is_pluely_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PLUELY_AVAILABLE


def pluely_memory_add(text: str, namespace: str = "pluely") -> str:
    """Store a note in the OKTIMAS memory layer under the pluely namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pluely_memory_search(query: str, namespace: str = "pluely", k: int = 3) -> list:
    """Search OKTIMAS memory for pluely notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pluely_get_info() -> dict:
    """Return pluely integration info for discovery/registry."""
    return {
        "name": "pluely",
        "repo": "https://github.com/iamsrikanthnani/pluely",
        "license": "unverified",
        "kind": "adapter",
        "available": _PLUELY_AVAILABLE,
        "load_error": _PLUELY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pluely_available",
            "pluely_memory_add",
            "pluely_memory_search",
        ],
    }


__all__ = [
    "is_pluely_available",
    "pluely_memory_add",
    "pluely_memory_search",
    "pluely_get_info",
]

if _PLUELY_AVAILABLE:
    _logger.info("pluely adapter configured")
else:
    _logger.debug("pluely adapter not configured")
