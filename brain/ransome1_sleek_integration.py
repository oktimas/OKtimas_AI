"""ransome1/sleek integration for OKTIMAS.

ransome1/sleek (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ransome1/sleek

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RANSOME1_SLEEK_URL',)
_RANSOME1_SLEEK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RANSOME1_SLEEK_ENDPOINT = _val
        break
_RANSOME1_SLEEK_AVAILABLE = bool(_RANSOME1_SLEEK_ENDPOINT)
_RANSOME1_SLEEK_IMPORT_ERROR = None if _RANSOME1_SLEEK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ransome1/sleek adapter"
)


_logger = logging.getLogger("oktimas.ransome1_sleek")


def is_ransome1_sleek_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RANSOME1_SLEEK_AVAILABLE


def ransome1_sleek_memory_add(text: str, namespace: str = "ransome1_sleek") -> str:
    """Store a note in the OKTIMAS memory layer under the ransome1/sleek namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ransome1_sleek_memory_search(query: str, namespace: str = "ransome1_sleek", k: int = 3) -> list:
    """Search OKTIMAS memory for ransome1/sleek notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ransome1_sleek_get_info() -> dict:
    """Return ransome1/sleek integration info for discovery/registry."""
    return {
        "name": "ransome1/sleek",
        "repo": "https://github.com/ransome1/sleek",
        "license": "unverified",
        "kind": "adapter",
        "available": _RANSOME1_SLEEK_AVAILABLE,
        "load_error": _RANSOME1_SLEEK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ransome1_sleek_available",
            "ransome1_sleek_memory_add",
            "ransome1_sleek_memory_search",
        ],
    }


__all__ = [
    "is_ransome1_sleek_available",
    "ransome1_sleek_memory_add",
    "ransome1_sleek_memory_search",
    "ransome1_sleek_get_info",
]

if _RANSOME1_SLEEK_AVAILABLE:
    _logger.info("ransome1/sleek adapter configured")
else:
    _logger.debug("ransome1/sleek adapter not configured")
