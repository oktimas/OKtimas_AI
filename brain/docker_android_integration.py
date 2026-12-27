"""docker-android integration for OKTIMAS.

docker-android (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/budtmo/docker-android

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DOCKER_ANDROID_URL',)
_DOCKER_ANDROID_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DOCKER_ANDROID_ENDPOINT = _val
        break
_DOCKER_ANDROID_AVAILABLE = bool(_DOCKER_ANDROID_ENDPOINT)
_DOCKER_ANDROID_IMPORT_ERROR = None if _DOCKER_ANDROID_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the docker-android adapter"
)


_logger = logging.getLogger("oktimas.docker_android")


def is_docker_android_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DOCKER_ANDROID_AVAILABLE


def docker_android_memory_add(text: str, namespace: str = "docker_android") -> str:
    """Store a note in the OKTIMAS memory layer under the docker-android namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def docker_android_memory_search(query: str, namespace: str = "docker_android", k: int = 3) -> list:
    """Search OKTIMAS memory for docker-android notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def docker_android_get_info() -> dict:
    """Return docker-android integration info for discovery/registry."""
    return {
        "name": "docker-android",
        "repo": "https://github.com/budtmo/docker-android",
        "license": "unverified",
        "kind": "adapter",
        "available": _DOCKER_ANDROID_AVAILABLE,
        "load_error": _DOCKER_ANDROID_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_docker_android_available",
            "docker_android_memory_add",
            "docker_android_memory_search",
        ],
    }


__all__ = [
    "is_docker_android_available",
    "docker_android_memory_add",
    "docker_android_memory_search",
    "docker_android_get_info",
]

if _DOCKER_ANDROID_AVAILABLE:
    _logger.info("docker-android adapter configured")
else:
    _logger.debug("docker-android adapter not configured")
