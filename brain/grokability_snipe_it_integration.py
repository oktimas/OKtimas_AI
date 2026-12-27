"""grokability/snipe-it integration for OKTIMAS.

grokability/snipe-it (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/grokability/snipe-it

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GROKABILITY_SNIPE_IT_URL',)
_GROKABILITY_SNIPE_IT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GROKABILITY_SNIPE_IT_ENDPOINT = _val
        break
_GROKABILITY_SNIPE_IT_AVAILABLE = bool(_GROKABILITY_SNIPE_IT_ENDPOINT)
_GROKABILITY_SNIPE_IT_IMPORT_ERROR = None if _GROKABILITY_SNIPE_IT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the grokability/snipe-it adapter"
)


_logger = logging.getLogger("oktimas.grokability_snipe_it")


def is_grokability_snipe_it_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GROKABILITY_SNIPE_IT_AVAILABLE


def grokability_snipe_it_memory_add(text: str, namespace: str = "grokability_snipe_it") -> str:
    """Store a note in the OKTIMAS memory layer under the grokability/snipe-it namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def grokability_snipe_it_memory_search(query: str, namespace: str = "grokability_snipe_it", k: int = 3) -> list:
    """Search OKTIMAS memory for grokability/snipe-it notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def grokability_snipe_it_get_info() -> dict:
    """Return grokability/snipe-it integration info for discovery/registry."""
    return {
        "name": "grokability/snipe-it",
        "repo": "https://github.com/grokability/snipe-it",
        "license": "unverified",
        "kind": "adapter",
        "available": _GROKABILITY_SNIPE_IT_AVAILABLE,
        "load_error": _GROKABILITY_SNIPE_IT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_grokability_snipe_it_available",
            "grokability_snipe_it_memory_add",
            "grokability_snipe_it_memory_search",
        ],
    }


__all__ = [
    "is_grokability_snipe_it_available",
    "grokability_snipe_it_memory_add",
    "grokability_snipe_it_memory_search",
    "grokability_snipe_it_get_info",
]

if _GROKABILITY_SNIPE_IT_AVAILABLE:
    _logger.info("grokability/snipe-it adapter configured")
else:
    _logger.debug("grokability/snipe-it adapter not configured")
