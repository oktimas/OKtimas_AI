"""kubernetes-the-hard-way integration for OKTIMAS.

kubernetes-the-hard-way (unverified) [1398] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kelseyhightower/kubernetes-the-hard-way

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_KUBERNETES_THE_HARD_WAY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KUBERNETES_THE_HARD_WAY_ENDPOINT = _val
        break
_KUBERNETES_THE_HARD_WAY_AVAILABLE = bool(_KUBERNETES_THE_HARD_WAY_ENDPOINT)
_KUBERNETES_THE_HARD_WAY_IMPORT_ERROR = None if _KUBERNETES_THE_HARD_WAY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kubernetes-the-hard-way adapter"
)


_logger = logging.getLogger("oktimas.kubernetes_the_hard_way")


def is_kubernetes_the_hard_way_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KUBERNETES_THE_HARD_WAY_AVAILABLE


def kubernetes_the_hard_way_memory_add(text: str, namespace: str = "kubernetes_the_hard_way") -> str:
    """Store a note in the OKTIMAS memory layer under the kubernetes-the-hard-way namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kubernetes_the_hard_way_memory_search(query: str, namespace: str = "kubernetes_the_hard_way", k: int = 3) -> list:
    """Search OKTIMAS memory for kubernetes-the-hard-way notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kubernetes_the_hard_way_get_info() -> dict:
    """Return kubernetes-the-hard-way integration info for discovery/registry."""
    return {
        "name": "kubernetes-the-hard-way",
        "repo": "https://github.com/kelseyhightower/kubernetes-the-hard-way",
        "license": "unverified",
        "kind": "adapter",
        "available": _KUBERNETES_THE_HARD_WAY_AVAILABLE,
        "load_error": _KUBERNETES_THE_HARD_WAY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kubernetes_the_hard_way_available",
            "kubernetes_the_hard_way_memory_add",
            "kubernetes_the_hard_way_memory_search",
        ],
    }


__all__ = [
    "is_kubernetes_the_hard_way_available",
    "kubernetes_the_hard_way_memory_add",
    "kubernetes_the_hard_way_memory_search",
    "kubernetes_the_hard_way_get_info",
]

if _KUBERNETES_THE_HARD_WAY_AVAILABLE:
    _logger.info("kubernetes-the-hard-way adapter configured")
else:
    _logger.debug("kubernetes-the-hard-way adapter not configured")
