"""kata-containers integration for OKTIMAS.

kata-containers (unverified) [1474] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kata-containers/kata-containers

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_KATA_CONTAINERS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KATA_CONTAINERS_ENDPOINT = _val
        break
_KATA_CONTAINERS_AVAILABLE = bool(_KATA_CONTAINERS_ENDPOINT)
_KATA_CONTAINERS_IMPORT_ERROR = None if _KATA_CONTAINERS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kata-containers adapter"
)


_logger = logging.getLogger("oktimas.kata_containers")


def is_kata_containers_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KATA_CONTAINERS_AVAILABLE


def kata_containers_memory_add(text: str, namespace: str = "kata_containers") -> str:
    """Store a note in the OKTIMAS memory layer under the kata-containers namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kata_containers_memory_search(query: str, namespace: str = "kata_containers", k: int = 3) -> list:
    """Search OKTIMAS memory for kata-containers notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kata_containers_get_info() -> dict:
    """Return kata-containers integration info for discovery/registry."""
    return {
        "name": "kata-containers",
        "repo": "https://github.com/kata-containers/kata-containers",
        "license": "unverified",
        "kind": "adapter",
        "available": _KATA_CONTAINERS_AVAILABLE,
        "load_error": _KATA_CONTAINERS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kata_containers_available",
            "kata_containers_memory_add",
            "kata_containers_memory_search",
        ],
    }


__all__ = [
    "is_kata_containers_available",
    "kata_containers_memory_add",
    "kata_containers_memory_search",
    "kata_containers_get_info",
]

if _KATA_CONTAINERS_AVAILABLE:
    _logger.info("kata-containers adapter configured")
else:
    _logger.debug("kata-containers adapter not configured")
