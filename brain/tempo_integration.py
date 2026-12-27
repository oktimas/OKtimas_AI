"""Tempo integration for OKTIMAS.

Tempo (unverified) [393] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/grafana/tempo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_TEMPO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TEMPO_ENDPOINT = _val
        break
_TEMPO_AVAILABLE = bool(_TEMPO_ENDPOINT)
_TEMPO_IMPORT_ERROR = None if _TEMPO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Tempo adapter"
)


_logger = logging.getLogger("oktimas.tempo")


def is_tempo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TEMPO_AVAILABLE


def tempo_memory_add(text: str, namespace: str = "tempo") -> str:
    """Store a note in the OKTIMAS memory layer under the Tempo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tempo_memory_search(query: str, namespace: str = "tempo", k: int = 3) -> list:
    """Search OKTIMAS memory for Tempo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tempo_get_info() -> dict:
    """Return Tempo integration info for discovery/registry."""
    return {
        "name": "Tempo",
        "repo": "https://github.com/grafana/tempo",
        "license": "unverified",
        "kind": "adapter",
        "available": _TEMPO_AVAILABLE,
        "load_error": _TEMPO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tempo_available",
            "tempo_memory_add",
            "tempo_memory_search",
        ],
    }


__all__ = [
    "is_tempo_available",
    "tempo_memory_add",
    "tempo_memory_search",
    "tempo_get_info",
]

if _TEMPO_AVAILABLE:
    _logger.info("Tempo adapter configured")
else:
    _logger.debug("Tempo adapter not configured")
