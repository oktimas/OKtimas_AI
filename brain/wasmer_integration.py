"""wasmer integration for OKTIMAS.

wasmer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wasmerio/wasmer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WASMER_URL',)
_WASMER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WASMER_ENDPOINT = _val
        break
_WASMER_AVAILABLE = bool(_WASMER_ENDPOINT)
_WASMER_IMPORT_ERROR = None if _WASMER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the wasmer adapter"
)


_logger = logging.getLogger("oktimas.wasmer")


def is_wasmer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WASMER_AVAILABLE


def wasmer_memory_add(text: str, namespace: str = "wasmer") -> str:
    """Store a note in the OKTIMAS memory layer under the wasmer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wasmer_memory_search(query: str, namespace: str = "wasmer", k: int = 3) -> list:
    """Search OKTIMAS memory for wasmer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wasmer_get_info() -> dict:
    """Return wasmer integration info for discovery/registry."""
    return {
        "name": "wasmer",
        "repo": "https://github.com/wasmerio/wasmer",
        "license": "unverified",
        "kind": "adapter",
        "available": _WASMER_AVAILABLE,
        "load_error": _WASMER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wasmer_available",
            "wasmer_memory_add",
            "wasmer_memory_search",
        ],
    }


__all__ = [
    "is_wasmer_available",
    "wasmer_memory_add",
    "wasmer_memory_search",
    "wasmer_get_info",
]

if _WASMER_AVAILABLE:
    _logger.info("wasmer adapter configured")
else:
    _logger.debug("wasmer adapter not configured")
