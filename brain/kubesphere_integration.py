"""kubesphere integration for OKTIMAS.

kubesphere (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kubesphere/kubesphere

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KUBESPHERE_URL',)
_KUBESPHERE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KUBESPHERE_ENDPOINT = _val
        break
_KUBESPHERE_AVAILABLE = bool(_KUBESPHERE_ENDPOINT)
_KUBESPHERE_IMPORT_ERROR = None if _KUBESPHERE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kubesphere adapter"
)


_logger = logging.getLogger("oktimas.kubesphere")


def is_kubesphere_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KUBESPHERE_AVAILABLE


def kubesphere_memory_add(text: str, namespace: str = "kubesphere") -> str:
    """Store a note in the OKTIMAS memory layer under the kubesphere namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kubesphere_memory_search(query: str, namespace: str = "kubesphere", k: int = 3) -> list:
    """Search OKTIMAS memory for kubesphere notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kubesphere_get_info() -> dict:
    """Return kubesphere integration info for discovery/registry."""
    return {
        "name": "kubesphere",
        "repo": "https://github.com/kubesphere/kubesphere",
        "license": "unverified",
        "kind": "adapter",
        "available": _KUBESPHERE_AVAILABLE,
        "load_error": _KUBESPHERE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kubesphere_available",
            "kubesphere_memory_add",
            "kubesphere_memory_search",
        ],
    }


__all__ = [
    "is_kubesphere_available",
    "kubesphere_memory_add",
    "kubesphere_memory_search",
    "kubesphere_get_info",
]

if _KUBESPHERE_AVAILABLE:
    _logger.info("kubesphere adapter configured")
else:
    _logger.debug("kubesphere adapter not configured")
