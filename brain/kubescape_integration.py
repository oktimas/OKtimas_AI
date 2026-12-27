"""Kubescape integration for OKTIMAS.

Kubescape (unverified) [277] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kubescape/kubescape

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KUBESCAPE_URL',)
_KUBESCAPE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KUBESCAPE_ENDPOINT = _val
        break
_KUBESCAPE_AVAILABLE = bool(_KUBESCAPE_ENDPOINT)
_KUBESCAPE_IMPORT_ERROR = None if _KUBESCAPE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Kubescape adapter"
)


_logger = logging.getLogger("oktimas.kubescape")


def is_kubescape_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KUBESCAPE_AVAILABLE


def kubescape_memory_add(text: str, namespace: str = "kubescape") -> str:
    """Store a note in the OKTIMAS memory layer under the Kubescape namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kubescape_memory_search(query: str, namespace: str = "kubescape", k: int = 3) -> list:
    """Search OKTIMAS memory for Kubescape notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kubescape_get_info() -> dict:
    """Return Kubescape integration info for discovery/registry."""
    return {
        "name": "Kubescape",
        "repo": "https://github.com/kubescape/kubescape",
        "license": "unverified",
        "kind": "adapter",
        "available": _KUBESCAPE_AVAILABLE,
        "load_error": _KUBESCAPE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kubescape_available",
            "kubescape_memory_add",
            "kubescape_memory_search",
        ],
    }


__all__ = [
    "is_kubescape_available",
    "kubescape_memory_add",
    "kubescape_memory_search",
    "kubescape_get_info",
]

if _KUBESCAPE_AVAILABLE:
    _logger.info("Kubescape adapter configured")
else:
    _logger.debug("Kubescape adapter not configured")
