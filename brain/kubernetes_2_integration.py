"""kubernetes integration for OKTIMAS.

kubernetes (unverified) [1397] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kubernetes/kubernetes

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_KUBERNETES_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KUBERNETES_2_ENDPOINT = _val
        break
_KUBERNETES_2_AVAILABLE = bool(_KUBERNETES_2_ENDPOINT)
_KUBERNETES_2_IMPORT_ERROR = None if _KUBERNETES_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kubernetes adapter"
)


_logger = logging.getLogger("oktimas.kubernetes_2")


def is_kubernetes_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KUBERNETES_2_AVAILABLE


def kubernetes_2_memory_add(text: str, namespace: str = "kubernetes_2") -> str:
    """Store a note in the OKTIMAS memory layer under the kubernetes namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kubernetes_2_memory_search(query: str, namespace: str = "kubernetes_2", k: int = 3) -> list:
    """Search OKTIMAS memory for kubernetes notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kubernetes_2_get_info() -> dict:
    """Return kubernetes integration info for discovery/registry."""
    return {
        "name": "kubernetes",
        "repo": "https://github.com/kubernetes/kubernetes",
        "license": "unverified",
        "kind": "adapter",
        "available": _KUBERNETES_2_AVAILABLE,
        "load_error": _KUBERNETES_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kubernetes_2_available",
            "kubernetes_2_memory_add",
            "kubernetes_2_memory_search",
        ],
    }


__all__ = [
    "is_kubernetes_2_available",
    "kubernetes_2_memory_add",
    "kubernetes_2_memory_search",
    "kubernetes_2_get_info",
]

if _KUBERNETES_2_AVAILABLE:
    _logger.info("kubernetes adapter configured")
else:
    _logger.debug("kubernetes adapter not configured")
