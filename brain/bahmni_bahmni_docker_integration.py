"""Bahmni/bahmni-docker integration for OKTIMAS.

Bahmni/bahmni-docker (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Bahmni/bahmni-docker

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BAHMNI_BAHMNI_DOCKER_URL',)
_BAHMNI_BAHMNI_DOCKER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BAHMNI_BAHMNI_DOCKER_ENDPOINT = _val
        break
_BAHMNI_BAHMNI_DOCKER_AVAILABLE = bool(_BAHMNI_BAHMNI_DOCKER_ENDPOINT)
_BAHMNI_BAHMNI_DOCKER_IMPORT_ERROR = None if _BAHMNI_BAHMNI_DOCKER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Bahmni/bahmni-docker adapter"
)


_logger = logging.getLogger("oktimas.bahmni_bahmni_docker")


def is_bahmni_bahmni_docker_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BAHMNI_BAHMNI_DOCKER_AVAILABLE


def bahmni_bahmni_docker_memory_add(text: str, namespace: str = "bahmni_bahmni_docker") -> str:
    """Store a note in the OKTIMAS memory layer under the Bahmni/bahmni-docker namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bahmni_bahmni_docker_memory_search(query: str, namespace: str = "bahmni_bahmni_docker", k: int = 3) -> list:
    """Search OKTIMAS memory for Bahmni/bahmni-docker notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bahmni_bahmni_docker_get_info() -> dict:
    """Return Bahmni/bahmni-docker integration info for discovery/registry."""
    return {
        "name": "Bahmni/bahmni-docker",
        "repo": "https://github.com/Bahmni/bahmni-docker",
        "license": "unverified",
        "kind": "adapter",
        "available": _BAHMNI_BAHMNI_DOCKER_AVAILABLE,
        "load_error": _BAHMNI_BAHMNI_DOCKER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bahmni_bahmni_docker_available",
            "bahmni_bahmni_docker_memory_add",
            "bahmni_bahmni_docker_memory_search",
        ],
    }


__all__ = [
    "is_bahmni_bahmni_docker_available",
    "bahmni_bahmni_docker_memory_add",
    "bahmni_bahmni_docker_memory_search",
    "bahmni_bahmni_docker_get_info",
]

if _BAHMNI_BAHMNI_DOCKER_AVAILABLE:
    _logger.info("Bahmni/bahmni-docker adapter configured")
else:
    _logger.debug("Bahmni/bahmni-docker adapter not configured")
