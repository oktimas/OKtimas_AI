"""amplifying-ai/awesome-generative-engine-optimization integration for OKTIMAS.

amplifying-ai/awesome-generative-engine-optimization (unverified) [1654] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/amplifying-ai/awesome-generative-engine-optimization

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AWESOME_GENERATIVE_ENGINE_OPTIMIZATION_URL',)
_AWESOME_GENERATIVE_ENGINE_OPTIMIZATION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_GENERATIVE_ENGINE_OPTIMIZATION_ENDPOINT = _val
        break
_AWESOME_GENERATIVE_ENGINE_OPTIMIZATION_AVAILABLE = bool(_AWESOME_GENERATIVE_ENGINE_OPTIMIZATION_ENDPOINT)
_AWESOME_GENERATIVE_ENGINE_OPTIMIZATION_IMPORT_ERROR = None if _AWESOME_GENERATIVE_ENGINE_OPTIMIZATION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the amplifying-ai/awesome-generative-engine-optimization adapter"
)


_logger = logging.getLogger("oktimas.awesome_generative_engine_optimization")


def is_awesome_generative_engine_optimization_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_GENERATIVE_ENGINE_OPTIMIZATION_AVAILABLE


def awesome_generative_engine_optimization_memory_add(text: str, namespace: str = "awesome_generative_engine_optimization") -> str:
    """Store a note in the OKTIMAS memory layer under the amplifying-ai/awesome-generative-engine-optimization namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_generative_engine_optimization_memory_search(query: str, namespace: str = "awesome_generative_engine_optimization", k: int = 3) -> list:
    """Search OKTIMAS memory for amplifying-ai/awesome-generative-engine-optimization notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_generative_engine_optimization_get_info() -> dict:
    """Return amplifying-ai/awesome-generative-engine-optimization integration info for discovery/registry."""
    return {
        "name": "amplifying-ai/awesome-generative-engine-optimization",
        "repo": "https://github.com/amplifying-ai/awesome-generative-engine-optimization",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_GENERATIVE_ENGINE_OPTIMIZATION_AVAILABLE,
        "load_error": _AWESOME_GENERATIVE_ENGINE_OPTIMIZATION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_generative_engine_optimization_available",
            "awesome_generative_engine_optimization_memory_add",
            "awesome_generative_engine_optimization_memory_search",
        ],
    }


__all__ = [
    "is_awesome_generative_engine_optimization_available",
    "awesome_generative_engine_optimization_memory_add",
    "awesome_generative_engine_optimization_memory_search",
    "awesome_generative_engine_optimization_get_info",
]

if _AWESOME_GENERATIVE_ENGINE_OPTIMIZATION_AVAILABLE:
    _logger.info("amplifying-ai/awesome-generative-engine-optimization adapter configured")
else:
    _logger.debug("amplifying-ai/awesome-generative-engine-optimization adapter not configured")
