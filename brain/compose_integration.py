"""Docker Compose integration for OKTIMAS.

Docker Compose (Apache License 2.0) [374] — optional Python package bridge with OKTIMAS memory.
https://github.com/docker/compose

License: Apache License 2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_COMPOSE_AVAILABLE = False
_COMPOSE_IMPORT_ERROR = None
try:
    import docker_compose  # type: ignore
    _COMPOSE_AVAILABLE = True
    _COMPOSE_IMPORT_ERROR = None
except BaseException as exc:
    _COMPOSE_AVAILABLE = False
    _COMPOSE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.compose")
_ENV_REQUIRED = ()


def is_compose_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _COMPOSE_AVAILABLE


def compose_memory_add(text: str, namespace: str = "compose") -> str:
    """Store a note in the OKTIMAS memory layer under the Docker Compose namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def compose_memory_search(query: str, namespace: str = "compose", k: int = 3) -> list:
    """Search OKTIMAS memory for Docker Compose notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def compose_get_info() -> dict:
    """Return Docker Compose integration info for discovery/registry."""
    info = {
        "name": "Docker Compose",
        "repo": "https://github.com/docker/compose",
        "license": "Apache License 2.0",
        "package": "docker-compose",
        "available": _COMPOSE_AVAILABLE,
        "load_error": _COMPOSE_IMPORT_ERROR,
        "capabilities": [
            "is_compose_available",
            "compose_memory_add",
            "compose_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_compose_available",
    "compose_memory_add",
    "compose_memory_search",
    "compose_get_info",
]

if _COMPOSE_AVAILABLE:
    _logger.info("Docker Compose integration loaded")
else:
    _logger.debug("Docker Compose not available - no-op bridge")
