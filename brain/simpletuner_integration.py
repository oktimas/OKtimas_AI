"""SimpleTuner integration for OKTIMAS.

SimpleTuner (unverified) [561] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bghira/SimpleTuner

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SIMPLETUNER_URL',)
_SIMPLETUNER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SIMPLETUNER_ENDPOINT = _val
        break
_SIMPLETUNER_AVAILABLE = bool(_SIMPLETUNER_ENDPOINT)
_SIMPLETUNER_IMPORT_ERROR = None if _SIMPLETUNER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SimpleTuner adapter"
)


_logger = logging.getLogger("oktimas.simpletuner")


def is_simpletuner_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SIMPLETUNER_AVAILABLE


def simpletuner_memory_add(text: str, namespace: str = "simpletuner") -> str:
    """Store a note in the OKTIMAS memory layer under the SimpleTuner namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def simpletuner_memory_search(query: str, namespace: str = "simpletuner", k: int = 3) -> list:
    """Search OKTIMAS memory for SimpleTuner notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def simpletuner_get_info() -> dict:
    """Return SimpleTuner integration info for discovery/registry."""
    return {
        "name": "SimpleTuner",
        "repo": "https://github.com/bghira/SimpleTuner",
        "license": "unverified",
        "kind": "adapter",
        "available": _SIMPLETUNER_AVAILABLE,
        "load_error": _SIMPLETUNER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_simpletuner_available",
            "simpletuner_memory_add",
            "simpletuner_memory_search",
        ],
    }


__all__ = [
    "is_simpletuner_available",
    "simpletuner_memory_add",
    "simpletuner_memory_search",
    "simpletuner_get_info",
]

if _SIMPLETUNER_AVAILABLE:
    _logger.info("SimpleTuner adapter configured")
else:
    _logger.debug("SimpleTuner adapter not configured")
