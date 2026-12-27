"""Podman integration for OKTIMAS.

Podman (Apache Software License) [379] — optional Python package bridge with OKTIMAS memory.
https://github.com/podman-container-tools/podman

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PODMAN_AVAILABLE = False
_PODMAN_IMPORT_ERROR = None
try:
    import podman  # type: ignore
    _PODMAN_AVAILABLE = True
    _PODMAN_IMPORT_ERROR = None
except BaseException as exc:
    _PODMAN_AVAILABLE = False
    _PODMAN_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.podman")
_ENV_REQUIRED = ('PODMAN_URL',)


def is_podman_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PODMAN_AVAILABLE


def podman_memory_add(text: str, namespace: str = "podman") -> str:
    """Store a note in the OKTIMAS memory layer under the Podman namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def podman_memory_search(query: str, namespace: str = "podman", k: int = 3) -> list:
    """Search OKTIMAS memory for Podman notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def podman_get_info() -> dict:
    """Return Podman integration info for discovery/registry."""
    info = {
        "name": "Podman",
        "repo": "https://github.com/podman-container-tools/podman",
        "license": "Apache Software License",
        "package": "podman",
        "available": _PODMAN_AVAILABLE,
        "load_error": _PODMAN_IMPORT_ERROR,
        "capabilities": [
            "is_podman_available",
            "podman_memory_add",
            "podman_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_podman_available",
    "podman_memory_add",
    "podman_memory_search",
    "podman_get_info",
]

if _PODMAN_AVAILABLE:
    _logger.info("Podman integration loaded")
else:
    _logger.debug("Podman not available - no-op bridge")
