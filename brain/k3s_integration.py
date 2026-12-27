"""k3s integration for OKTIMAS.

k3s (unverified) [404] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/k3s-io/k3s

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_K3S_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _K3S_ENDPOINT = _val
        break
_K3S_AVAILABLE = bool(_K3S_ENDPOINT)
_K3S_IMPORT_ERROR = None if _K3S_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the k3s adapter"
)


_logger = logging.getLogger("oktimas.k3s")


def is_k3s_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _K3S_AVAILABLE


def k3s_memory_add(text: str, namespace: str = "k3s") -> str:
    """Store a note in the OKTIMAS memory layer under the k3s namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def k3s_memory_search(query: str, namespace: str = "k3s", k: int = 3) -> list:
    """Search OKTIMAS memory for k3s notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def k3s_get_info() -> dict:
    """Return k3s integration info for discovery/registry."""
    return {
        "name": "k3s",
        "repo": "https://github.com/k3s-io/k3s",
        "license": "unverified",
        "kind": "adapter",
        "available": _K3S_AVAILABLE,
        "load_error": _K3S_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_k3s_available",
            "k3s_memory_add",
            "k3s_memory_search",
        ],
    }


__all__ = [
    "is_k3s_available",
    "k3s_memory_add",
    "k3s_memory_search",
    "k3s_get_info",
]

if _K3S_AVAILABLE:
    _logger.info("k3s adapter configured")
else:
    _logger.debug("k3s adapter not configured")
