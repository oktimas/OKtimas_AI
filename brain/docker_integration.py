"""Docker (Moby) integration for OKTIMAS.

Provides select Docker capabilities integrated into the OKTIMAS framework.
Docker/Moby is an open-source containerization platform.

License: Apache 2.0 (compatible with OKTIMAS)
"""

from __future__ import annotations

import logging

# Docker integration - check via docker package or binary
_DOCKER_AVAILABLE = False

try:
    import docker  # noqa
    _DOCKER_AVAILABLE = True
except Exception:
    try:
        import shutil
        import subprocess
        if shutil.which("docker"):
            _DOCKER_AVAILABLE = True
    except Exception:
        _DOCKER_AVAILABLE = False

_logger = logging.getLogger("oktimas.docker")


def is_docker_available() -> bool:
    """Check if Docker is available in the current environment."""
    return _DOCKER_AVAILABLE


def docker_get_info() -> dict:
    """Return Docker integration info."""
    return {
        "name": "Docker (Moby)",
        "url": "https://github.com/moby/moby",
        "license": "Apache-2.0",
        "available": _DOCKER_AVAILABLE,
    }


def docker_list_containers() -> list:
    """List running containers."""
    if not _DOCKER_AVAILABLE:
        return []
    try:
        import docker as _docker
        client = _docker.from_env()
        return [
            {"id": c.id[:12], "name": c.name, "status": c.status}
            for c in client.containers.list()
        ]
    except Exception as e:
        _logger.error("Docker list failed: %s", e)
        return []


def docker_memory_add(text: str, namespace: str = "docker") -> str:
    """Add memory to Docker namespace."""
    try:
        from brain.memory_layer import memory_add
        return memory_add(text, namespace)
    except Exception:
        return "Memory layer unavailable"


def docker_memory_search(query: str, namespace: str = "docker", k: int = 3) -> list:
    """Search Docker namespace memory."""
    try:
        from brain.memory_layer import memory_search
        return memory_search(query, namespace, k)
    except Exception:
        return []


__all__ = [
    "is_docker_available",
    "docker_get_info",
    "docker_list_containers",
    "docker_memory_add",
    "docker_memory_search",
]

if _DOCKER_AVAILABLE:
    _logger.info("Docker integration loaded successfully")
else:
    _logger.debug("Docker not available - integration will be no-op")
