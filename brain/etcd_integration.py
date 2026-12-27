"""etcd integration for OKTIMAS.

etcd (unverified) [457] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/etcd-io/etcd

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ETCD_URL',)
_ETCD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ETCD_ENDPOINT = _val
        break
_ETCD_AVAILABLE = bool(_ETCD_ENDPOINT)
_ETCD_IMPORT_ERROR = None if _ETCD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the etcd adapter"
)


_logger = logging.getLogger("oktimas.etcd")


def is_etcd_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ETCD_AVAILABLE


def etcd_memory_add(text: str, namespace: str = "etcd") -> str:
    """Store a note in the OKTIMAS memory layer under the etcd namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def etcd_memory_search(query: str, namespace: str = "etcd", k: int = 3) -> list:
    """Search OKTIMAS memory for etcd notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def etcd_get_info() -> dict:
    """Return etcd integration info for discovery/registry."""
    return {
        "name": "etcd",
        "repo": "https://github.com/etcd-io/etcd",
        "license": "unverified",
        "kind": "adapter",
        "available": _ETCD_AVAILABLE,
        "load_error": _ETCD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_etcd_available",
            "etcd_memory_add",
            "etcd_memory_search",
        ],
    }


__all__ = [
    "is_etcd_available",
    "etcd_memory_add",
    "etcd_memory_search",
    "etcd_get_info",
]

if _ETCD_AVAILABLE:
    _logger.info("etcd adapter configured")
else:
    _logger.debug("etcd adapter not configured")
