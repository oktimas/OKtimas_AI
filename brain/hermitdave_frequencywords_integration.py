"""hermitdave/FrequencyWords integration for OKTIMAS.

hermitdave/FrequencyWords (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hermitdave/FrequencyWords

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HERMITDAVE_FREQUENCYWORDS_URL',)
_HERMITDAVE_FREQUENCYWORDS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HERMITDAVE_FREQUENCYWORDS_ENDPOINT = _val
        break
_HERMITDAVE_FREQUENCYWORDS_AVAILABLE = bool(_HERMITDAVE_FREQUENCYWORDS_ENDPOINT)
_HERMITDAVE_FREQUENCYWORDS_IMPORT_ERROR = None if _HERMITDAVE_FREQUENCYWORDS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the hermitdave/FrequencyWords adapter"
)


_logger = logging.getLogger("oktimas.hermitdave_frequencywords")


def is_hermitdave_frequencywords_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HERMITDAVE_FREQUENCYWORDS_AVAILABLE


def hermitdave_frequencywords_memory_add(text: str, namespace: str = "hermitdave_frequencywords") -> str:
    """Store a note in the OKTIMAS memory layer under the hermitdave/FrequencyWords namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hermitdave_frequencywords_memory_search(query: str, namespace: str = "hermitdave_frequencywords", k: int = 3) -> list:
    """Search OKTIMAS memory for hermitdave/FrequencyWords notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hermitdave_frequencywords_get_info() -> dict:
    """Return hermitdave/FrequencyWords integration info for discovery/registry."""
    return {
        "name": "hermitdave/FrequencyWords",
        "repo": "https://github.com/hermitdave/FrequencyWords",
        "license": "unverified",
        "kind": "adapter",
        "available": _HERMITDAVE_FREQUENCYWORDS_AVAILABLE,
        "load_error": _HERMITDAVE_FREQUENCYWORDS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hermitdave_frequencywords_available",
            "hermitdave_frequencywords_memory_add",
            "hermitdave_frequencywords_memory_search",
        ],
    }


__all__ = [
    "is_hermitdave_frequencywords_available",
    "hermitdave_frequencywords_memory_add",
    "hermitdave_frequencywords_memory_search",
    "hermitdave_frequencywords_get_info",
]

if _HERMITDAVE_FREQUENCYWORDS_AVAILABLE:
    _logger.info("hermitdave/FrequencyWords adapter configured")
else:
    _logger.debug("hermitdave/FrequencyWords adapter not configured")
