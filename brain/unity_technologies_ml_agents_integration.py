"""ml-agents integration for OKTIMAS.

ml-agents (license NOASSERTION) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/unity-technologies/ml-agents

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UNITY_TECHNOLOGIES_ML_AGENTS_URL',)
_UNITY_TECHNOLOGIES_ML_AGENTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UNITY_TECHNOLOGIES_ML_AGENTS_ENDPOINT = _val
        break
_UNITY_TECHNOLOGIES_ML_AGENTS_AVAILABLE = bool(_UNITY_TECHNOLOGIES_ML_AGENTS_ENDPOINT)
_UNITY_TECHNOLOGIES_ML_AGENTS_IMPORT_ERROR = None if _UNITY_TECHNOLOGIES_ML_AGENTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ml-agents adapter"
)


_logger = logging.getLogger("oktimas.unity_technologies_ml_agents")


def is_unity_technologies_ml_agents_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UNITY_TECHNOLOGIES_ML_AGENTS_AVAILABLE


def unity_technologies_ml_agents_memory_add(text: str, namespace: str = "unity_technologies_ml_agents") -> str:
    """Store a note in the OKTIMAS memory layer under the ml-agents namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def unity_technologies_ml_agents_memory_search(query: str, namespace: str = "unity_technologies_ml_agents", k: int = 3) -> list:
    """Search OKTIMAS memory for ml-agents notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def unity_technologies_ml_agents_get_info() -> dict:
    """Return ml-agents integration info for discovery/registry."""
    return {
        "name": "ml-agents",
        "repo": "https://github.com/unity-technologies/ml-agents",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _UNITY_TECHNOLOGIES_ML_AGENTS_AVAILABLE,
        "load_error": _UNITY_TECHNOLOGIES_ML_AGENTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_unity_technologies_ml_agents_available",
            "unity_technologies_ml_agents_memory_add",
            "unity_technologies_ml_agents_memory_search",
        ],
    }


__all__ = [
    "is_unity_technologies_ml_agents_available",
    "unity_technologies_ml_agents_memory_add",
    "unity_technologies_ml_agents_memory_search",
    "unity_technologies_ml_agents_get_info",
]

if _UNITY_TECHNOLOGIES_ML_AGENTS_AVAILABLE:
    _logger.info("ml-agents adapter configured")
else:
    _logger.debug("ml-agents adapter not configured")
