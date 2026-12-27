"""awesome-production-machine-learning integration for OKTIMAS.

awesome-production-machine-learning (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ethicalml/awesome-production-machine-learning

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ETHICALML_AWESOME_PRODUCTION_MACHINE_LEARNING_URL',)
_ETHICALML_AWESOME_PRODUCTION_MACHINE_LEARNING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ETHICALML_AWESOME_PRODUCTION_MACHINE_LEARNING_ENDPOINT = _val
        break
_ETHICALML_AWESOME_PRODUCTION_MACHINE_LEARNING_AVAILABLE = bool(_ETHICALML_AWESOME_PRODUCTION_MACHINE_LEARNING_ENDPOINT)
_ETHICALML_AWESOME_PRODUCTION_MACHINE_LEARNING_IMPORT_ERROR = None if _ETHICALML_AWESOME_PRODUCTION_MACHINE_LEARNING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the awesome-production-machine-learning adapter"
)


_logger = logging.getLogger("oktimas.ethicalml_awesome_production_machine_learning")


def is_ethicalml_awesome_production_machine_learning_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ETHICALML_AWESOME_PRODUCTION_MACHINE_LEARNING_AVAILABLE


def ethicalml_awesome_production_machine_learning_memory_add(text: str, namespace: str = "ethicalml_awesome_production_machine_learning") -> str:
    """Store a note in the OKTIMAS memory layer under the awesome-production-machine-learning namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ethicalml_awesome_production_machine_learning_memory_search(query: str, namespace: str = "ethicalml_awesome_production_machine_learning", k: int = 3) -> list:
    """Search OKTIMAS memory for awesome-production-machine-learning notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ethicalml_awesome_production_machine_learning_get_info() -> dict:
    """Return awesome-production-machine-learning integration info for discovery/registry."""
    return {
        "name": "awesome-production-machine-learning",
        "repo": "https://github.com/ethicalml/awesome-production-machine-learning",
        "license": "MIT",
        "kind": "adapter",
        "available": _ETHICALML_AWESOME_PRODUCTION_MACHINE_LEARNING_AVAILABLE,
        "load_error": _ETHICALML_AWESOME_PRODUCTION_MACHINE_LEARNING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ethicalml_awesome_production_machine_learning_available",
            "ethicalml_awesome_production_machine_learning_memory_add",
            "ethicalml_awesome_production_machine_learning_memory_search",
        ],
    }


__all__ = [
    "is_ethicalml_awesome_production_machine_learning_available",
    "ethicalml_awesome_production_machine_learning_memory_add",
    "ethicalml_awesome_production_machine_learning_memory_search",
    "ethicalml_awesome_production_machine_learning_get_info",
]

if _ETHICALML_AWESOME_PRODUCTION_MACHINE_LEARNING_AVAILABLE:
    _logger.info("awesome-production-machine-learning adapter configured")
else:
    _logger.debug("awesome-production-machine-learning adapter not configured")
