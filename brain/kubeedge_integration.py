"""KubeEdge integration for OKTIMAS.

KubeEdge (unverified) [812] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kubeedge/kubeedge

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_KUBEEDGE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KUBEEDGE_ENDPOINT = _val
        break
_KUBEEDGE_AVAILABLE = bool(_KUBEEDGE_ENDPOINT)
_KUBEEDGE_IMPORT_ERROR = None if _KUBEEDGE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the KubeEdge adapter"
)


_logger = logging.getLogger("oktimas.kubeedge")


def is_kubeedge_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KUBEEDGE_AVAILABLE


def kubeedge_memory_add(text: str, namespace: str = "kubeedge") -> str:
    """Store a note in the OKTIMAS memory layer under the KubeEdge namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kubeedge_memory_search(query: str, namespace: str = "kubeedge", k: int = 3) -> list:
    """Search OKTIMAS memory for KubeEdge notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kubeedge_get_info() -> dict:
    """Return KubeEdge integration info for discovery/registry."""
    return {
        "name": "KubeEdge",
        "repo": "https://github.com/kubeedge/kubeedge",
        "license": "unverified",
        "kind": "adapter",
        "available": _KUBEEDGE_AVAILABLE,
        "load_error": _KUBEEDGE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kubeedge_available",
            "kubeedge_memory_add",
            "kubeedge_memory_search",
        ],
    }


__all__ = [
    "is_kubeedge_available",
    "kubeedge_memory_add",
    "kubeedge_memory_search",
    "kubeedge_get_info",
]

if _KUBEEDGE_AVAILABLE:
    _logger.info("KubeEdge adapter configured")
else:
    _logger.debug("KubeEdge adapter not configured")
