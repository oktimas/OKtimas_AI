"""elephant-goldfish-model integration for OKTIMAS.

elephant-goldfish-model (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/google/elephant-goldfish-model

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ELEPHANT_GOLDFISH_MODEL_URL',)
_ELEPHANT_GOLDFISH_MODEL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ELEPHANT_GOLDFISH_MODEL_ENDPOINT = _val
        break
_ELEPHANT_GOLDFISH_MODEL_AVAILABLE = bool(_ELEPHANT_GOLDFISH_MODEL_ENDPOINT)
_ELEPHANT_GOLDFISH_MODEL_IMPORT_ERROR = None if _ELEPHANT_GOLDFISH_MODEL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the elephant-goldfish-model adapter"
)


_logger = logging.getLogger("oktimas.elephant_goldfish_model")


def is_elephant_goldfish_model_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ELEPHANT_GOLDFISH_MODEL_AVAILABLE


def elephant_goldfish_model_memory_add(text: str, namespace: str = "elephant_goldfish_model") -> str:
    """Store a note in the OKTIMAS memory layer under the elephant-goldfish-model namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def elephant_goldfish_model_memory_search(query: str, namespace: str = "elephant_goldfish_model", k: int = 3) -> list:
    """Search OKTIMAS memory for elephant-goldfish-model notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def elephant_goldfish_model_get_info() -> dict:
    """Return elephant-goldfish-model integration info for discovery/registry."""
    return {
        "name": "elephant-goldfish-model",
        "repo": "https://github.com/google/elephant-goldfish-model",
        "license": "unverified",
        "kind": "adapter",
        "available": _ELEPHANT_GOLDFISH_MODEL_AVAILABLE,
        "load_error": _ELEPHANT_GOLDFISH_MODEL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_elephant_goldfish_model_available",
            "elephant_goldfish_model_memory_add",
            "elephant_goldfish_model_memory_search",
        ],
    }


__all__ = [
    "is_elephant_goldfish_model_available",
    "elephant_goldfish_model_memory_add",
    "elephant_goldfish_model_memory_search",
    "elephant_goldfish_model_get_info",
]

if _ELEPHANT_GOLDFISH_MODEL_AVAILABLE:
    _logger.info("elephant-goldfish-model adapter configured")
else:
    _logger.debug("elephant-goldfish-model adapter not configured")
