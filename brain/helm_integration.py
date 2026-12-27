"""HELM integration for OKTIMAS.

HELM (Apache-2.0) [B188] — optional Python package bridge with OKTIMAS memory.
https://github.com/stanford-crfm/helm

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_HELM_AVAILABLE = False
_HELM_IMPORT_ERROR = None
try:
    import helm  # type: ignore
    _HELM_AVAILABLE = True
    _HELM_IMPORT_ERROR = None
except BaseException as exc:
    _HELM_AVAILABLE = False
    _HELM_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.helm")
_ENV_REQUIRED = ()


def is_helm_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _HELM_AVAILABLE


def helm_memory_add(text: str, namespace: str = "helm") -> str:
    """Store a note in the OKTIMAS memory layer under the HELM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def helm_memory_search(query: str, namespace: str = "helm", k: int = 3) -> list:
    """Search OKTIMAS memory for HELM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def helm_get_info() -> dict:
    """Return HELM integration info for discovery/registry."""
    info = {
        "name": "HELM",
        "repo": "https://github.com/stanford-crfm/helm",
        "license": "Apache-2.0",
        "package": "crfm-helm",
        "available": _HELM_AVAILABLE,
        "load_error": _HELM_IMPORT_ERROR,
        "capabilities": [
            "is_helm_available",
            "helm_memory_add",
            "helm_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_helm_available",
    "helm_memory_add",
    "helm_memory_search",
    "helm_get_info",
]

if _HELM_AVAILABLE:
    _logger.info("HELM integration loaded")
else:
    _logger.debug("HELM not available - no-op bridge")
