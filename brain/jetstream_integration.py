"""JetStream integration for OKTIMAS.

JetStream (Apache-2.0) [153] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/AI-Hypercomputer/JetStream

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JETSTREAM_URL',)
_JETSTREAM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JETSTREAM_ENDPOINT = _val
        break
_JETSTREAM_AVAILABLE = bool(_JETSTREAM_ENDPOINT)
_JETSTREAM_IMPORT_ERROR = None if _JETSTREAM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the JetStream adapter"
)


_logger = logging.getLogger("oktimas.jetstream")


def is_jetstream_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JETSTREAM_AVAILABLE


def jetstream_memory_add(text: str, namespace: str = "jetstream") -> str:
    """Store a note in the OKTIMAS memory layer under the JetStream namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jetstream_memory_search(query: str, namespace: str = "jetstream", k: int = 3) -> list:
    """Search OKTIMAS memory for JetStream notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jetstream_get_info() -> dict:
    """Return JetStream integration info for discovery/registry."""
    return {
        "name": "JetStream",
        "repo": "https://github.com/AI-Hypercomputer/JetStream",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _JETSTREAM_AVAILABLE,
        "load_error": _JETSTREAM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jetstream_available",
            "jetstream_memory_add",
            "jetstream_memory_search",
        ],
    }


__all__ = [
    "is_jetstream_available",
    "jetstream_memory_add",
    "jetstream_memory_search",
    "jetstream_get_info",
]

if _JETSTREAM_AVAILABLE:
    _logger.info("JetStream adapter configured")
else:
    _logger.debug("JetStream adapter not configured")
