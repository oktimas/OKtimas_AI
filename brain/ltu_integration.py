"""LTU integration for OKTIMAS.

LTU (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/yuangongnd/ltu

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LTU_URL',)
_LTU_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LTU_ENDPOINT = _val
        break
_LTU_AVAILABLE = bool(_LTU_ENDPOINT)
_LTU_IMPORT_ERROR = None if _LTU_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LTU adapter"
)


_logger = logging.getLogger("oktimas.ltu")


def is_ltu_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LTU_AVAILABLE


def ltu_memory_add(text: str, namespace: str = "ltu") -> str:
    """Store a note in the OKTIMAS memory layer under the LTU namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ltu_memory_search(query: str, namespace: str = "ltu", k: int = 3) -> list:
    """Search OKTIMAS memory for LTU notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ltu_get_info() -> dict:
    """Return LTU integration info for discovery/registry."""
    return {
        "name": "LTU",
        "repo": "https://github.com/yuangongnd/ltu",
        "license": "unverified",
        "kind": "adapter",
        "available": _LTU_AVAILABLE,
        "load_error": _LTU_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ltu_available",
            "ltu_memory_add",
            "ltu_memory_search",
        ],
    }


__all__ = [
    "is_ltu_available",
    "ltu_memory_add",
    "ltu_memory_search",
    "ltu_get_info",
]

if _LTU_AVAILABLE:
    _logger.info("LTU adapter configured")
else:
    _logger.debug("LTU adapter not configured")
