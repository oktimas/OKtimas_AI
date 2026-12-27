"""manifoldmarkets/manifold integration for OKTIMAS.

manifoldmarkets/manifold (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/manifoldmarkets/manifold

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MANIFOLDMARKETS_MANIFOLD_URL',)
_MANIFOLDMARKETS_MANIFOLD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MANIFOLDMARKETS_MANIFOLD_ENDPOINT = _val
        break
_MANIFOLDMARKETS_MANIFOLD_AVAILABLE = bool(_MANIFOLDMARKETS_MANIFOLD_ENDPOINT)
_MANIFOLDMARKETS_MANIFOLD_IMPORT_ERROR = None if _MANIFOLDMARKETS_MANIFOLD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the manifoldmarkets/manifold adapter"
)


_logger = logging.getLogger("oktimas.manifoldmarkets_manifold")


def is_manifoldmarkets_manifold_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MANIFOLDMARKETS_MANIFOLD_AVAILABLE


def manifoldmarkets_manifold_memory_add(text: str, namespace: str = "manifoldmarkets_manifold") -> str:
    """Store a note in the OKTIMAS memory layer under the manifoldmarkets/manifold namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def manifoldmarkets_manifold_memory_search(query: str, namespace: str = "manifoldmarkets_manifold", k: int = 3) -> list:
    """Search OKTIMAS memory for manifoldmarkets/manifold notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def manifoldmarkets_manifold_get_info() -> dict:
    """Return manifoldmarkets/manifold integration info for discovery/registry."""
    return {
        "name": "manifoldmarkets/manifold",
        "repo": "https://github.com/manifoldmarkets/manifold",
        "license": "unverified",
        "kind": "adapter",
        "available": _MANIFOLDMARKETS_MANIFOLD_AVAILABLE,
        "load_error": _MANIFOLDMARKETS_MANIFOLD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_manifoldmarkets_manifold_available",
            "manifoldmarkets_manifold_memory_add",
            "manifoldmarkets_manifold_memory_search",
        ],
    }


__all__ = [
    "is_manifoldmarkets_manifold_available",
    "manifoldmarkets_manifold_memory_add",
    "manifoldmarkets_manifold_memory_search",
    "manifoldmarkets_manifold_get_info",
]

if _MANIFOLDMARKETS_MANIFOLD_AVAILABLE:
    _logger.info("manifoldmarkets/manifold adapter configured")
else:
    _logger.debug("manifoldmarkets/manifold adapter not configured")
