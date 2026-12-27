"""leedl-tutorial integration for OKTIMAS.

leedl-tutorial (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/datawhalechina/leedl-tutorial

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LEEDL_TUTORIAL_URL',)
_LEEDL_TUTORIAL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LEEDL_TUTORIAL_ENDPOINT = _val
        break
_LEEDL_TUTORIAL_AVAILABLE = bool(_LEEDL_TUTORIAL_ENDPOINT)
_LEEDL_TUTORIAL_IMPORT_ERROR = None if _LEEDL_TUTORIAL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the leedl-tutorial adapter"
)


_logger = logging.getLogger("oktimas.leedl_tutorial")


def is_leedl_tutorial_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LEEDL_TUTORIAL_AVAILABLE


def leedl_tutorial_memory_add(text: str, namespace: str = "leedl_tutorial") -> str:
    """Store a note in the OKTIMAS memory layer under the leedl-tutorial namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def leedl_tutorial_memory_search(query: str, namespace: str = "leedl_tutorial", k: int = 3) -> list:
    """Search OKTIMAS memory for leedl-tutorial notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def leedl_tutorial_get_info() -> dict:
    """Return leedl-tutorial integration info for discovery/registry."""
    return {
        "name": "leedl-tutorial",
        "repo": "https://github.com/datawhalechina/leedl-tutorial",
        "license": "unverified",
        "kind": "adapter",
        "available": _LEEDL_TUTORIAL_AVAILABLE,
        "load_error": _LEEDL_TUTORIAL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_leedl_tutorial_available",
            "leedl_tutorial_memory_add",
            "leedl_tutorial_memory_search",
        ],
    }


__all__ = [
    "is_leedl_tutorial_available",
    "leedl_tutorial_memory_add",
    "leedl_tutorial_memory_search",
    "leedl_tutorial_get_info",
]

if _LEEDL_TUTORIAL_AVAILABLE:
    _logger.info("leedl-tutorial adapter configured")
else:
    _logger.debug("leedl-tutorial adapter not configured")
