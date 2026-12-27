"""Delayed Streams Modeling integration for OKTIMAS.

Delayed Streams Modeling (unverified) [198] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kyutai-labs/delayed-streams-modeling

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DELAYED_STREAMS_MODELING_URL',)
_DELAYED_STREAMS_MODELING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DELAYED_STREAMS_MODELING_ENDPOINT = _val
        break
_DELAYED_STREAMS_MODELING_AVAILABLE = bool(_DELAYED_STREAMS_MODELING_ENDPOINT)
_DELAYED_STREAMS_MODELING_IMPORT_ERROR = None if _DELAYED_STREAMS_MODELING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Delayed Streams Modeling adapter"
)


_logger = logging.getLogger("oktimas.delayed_streams_modeling")


def is_delayed_streams_modeling_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DELAYED_STREAMS_MODELING_AVAILABLE


def delayed_streams_modeling_memory_add(text: str, namespace: str = "delayed_streams_modeling") -> str:
    """Store a note in the OKTIMAS memory layer under the Delayed Streams Modeling namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def delayed_streams_modeling_memory_search(query: str, namespace: str = "delayed_streams_modeling", k: int = 3) -> list:
    """Search OKTIMAS memory for Delayed Streams Modeling notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def delayed_streams_modeling_get_info() -> dict:
    """Return Delayed Streams Modeling integration info for discovery/registry."""
    return {
        "name": "Delayed Streams Modeling",
        "repo": "https://github.com/kyutai-labs/delayed-streams-modeling",
        "license": "unverified",
        "kind": "adapter",
        "available": _DELAYED_STREAMS_MODELING_AVAILABLE,
        "load_error": _DELAYED_STREAMS_MODELING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_delayed_streams_modeling_available",
            "delayed_streams_modeling_memory_add",
            "delayed_streams_modeling_memory_search",
        ],
    }


__all__ = [
    "is_delayed_streams_modeling_available",
    "delayed_streams_modeling_memory_add",
    "delayed_streams_modeling_memory_search",
    "delayed_streams_modeling_get_info",
]

if _DELAYED_STREAMS_MODELING_AVAILABLE:
    _logger.info("Delayed Streams Modeling adapter configured")
else:
    _logger.debug("Delayed Streams Modeling adapter not configured")
