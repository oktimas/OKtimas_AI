"""kimai/docker-compose integration for OKTIMAS.

kimai/docker-compose (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kimai/docker-compose

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KIMAI_DOCKER_COMPOSE_URL',)
_KIMAI_DOCKER_COMPOSE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KIMAI_DOCKER_COMPOSE_ENDPOINT = _val
        break
_KIMAI_DOCKER_COMPOSE_AVAILABLE = bool(_KIMAI_DOCKER_COMPOSE_ENDPOINT)
_KIMAI_DOCKER_COMPOSE_IMPORT_ERROR = None if _KIMAI_DOCKER_COMPOSE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kimai/docker-compose adapter"
)


_logger = logging.getLogger("oktimas.kimai_docker_compose")


def is_kimai_docker_compose_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KIMAI_DOCKER_COMPOSE_AVAILABLE


def kimai_docker_compose_memory_add(text: str, namespace: str = "kimai_docker_compose") -> str:
    """Store a note in the OKTIMAS memory layer under the kimai/docker-compose namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kimai_docker_compose_memory_search(query: str, namespace: str = "kimai_docker_compose", k: int = 3) -> list:
    """Search OKTIMAS memory for kimai/docker-compose notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kimai_docker_compose_get_info() -> dict:
    """Return kimai/docker-compose integration info for discovery/registry."""
    return {
        "name": "kimai/docker-compose",
        "repo": "https://github.com/kimai/docker-compose",
        "license": "unverified",
        "kind": "adapter",
        "available": _KIMAI_DOCKER_COMPOSE_AVAILABLE,
        "load_error": _KIMAI_DOCKER_COMPOSE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kimai_docker_compose_available",
            "kimai_docker_compose_memory_add",
            "kimai_docker_compose_memory_search",
        ],
    }


__all__ = [
    "is_kimai_docker_compose_available",
    "kimai_docker_compose_memory_add",
    "kimai_docker_compose_memory_search",
    "kimai_docker_compose_get_info",
]

if _KIMAI_DOCKER_COMPOSE_AVAILABLE:
    _logger.info("kimai/docker-compose adapter configured")
else:
    _logger.debug("kimai/docker-compose adapter not configured")
