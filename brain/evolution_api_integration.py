"""Evolution API integration for OKTIMAS.

WhatsApp REST gateway (unofficial).
https://github.com/EvolutionAPI/evolution-api

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EVOLUTION_API_URL',)
_EVOLUTION_API_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EVOLUTION_API_ENDPOINT = _val
        break
_EVOLUTION_API_AVAILABLE = bool(_EVOLUTION_API_ENDPOINT)
_EVOLUTION_API_IMPORT_ERROR = None if _EVOLUTION_API_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Evolution API adapter"
)


_logger = logging.getLogger("oktimas.evolution_api")


def is_evolution_api_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EVOLUTION_API_AVAILABLE


def evolution_api_memory_add(text: str, namespace: str = "evolution_api") -> str:
    """Store a note in the OKTIMAS memory layer under the Evolution API namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def evolution_api_memory_search(query: str, namespace: str = "evolution_api", k: int = 3) -> list:
    """Search OKTIMAS memory for Evolution API notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def evolution_api_get_info() -> dict:
    """Return Evolution API integration info for discovery/registry."""
    return {
        "name": "Evolution API",
        "repo": "https://github.com/EvolutionAPI/evolution-api",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _EVOLUTION_API_AVAILABLE,
        "load_error": _EVOLUTION_API_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_evolution_api_available",
            "evolution_api_memory_add",
            "evolution_api_memory_search",
        ],
    }


__all__ = [
    "is_evolution_api_available",
    "evolution_api_memory_add",
    "evolution_api_memory_search",
    "evolution_api_get_info",
]

if _EVOLUTION_API_AVAILABLE:
    _logger.info("Evolution API adapter configured")
else:
    _logger.debug("Evolution API adapter not configured")
