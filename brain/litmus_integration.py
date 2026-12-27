"""litmus integration for OKTIMAS.

litmus (unverified) [1391] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/litmuschaos/litmus

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_LITMUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LITMUS_ENDPOINT = _val
        break
_LITMUS_AVAILABLE = bool(_LITMUS_ENDPOINT)
_LITMUS_IMPORT_ERROR = None if _LITMUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the litmus adapter"
)


_logger = logging.getLogger("oktimas.litmus")


def is_litmus_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LITMUS_AVAILABLE


def litmus_memory_add(text: str, namespace: str = "litmus") -> str:
    """Store a note in the OKTIMAS memory layer under the litmus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def litmus_memory_search(query: str, namespace: str = "litmus", k: int = 3) -> list:
    """Search OKTIMAS memory for litmus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def litmus_get_info() -> dict:
    """Return litmus integration info for discovery/registry."""
    return {
        "name": "litmus",
        "repo": "https://github.com/litmuschaos/litmus",
        "license": "unverified",
        "kind": "adapter",
        "available": _LITMUS_AVAILABLE,
        "load_error": _LITMUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_litmus_available",
            "litmus_memory_add",
            "litmus_memory_search",
        ],
    }


__all__ = [
    "is_litmus_available",
    "litmus_memory_add",
    "litmus_memory_search",
    "litmus_get_info",
]

if _LITMUS_AVAILABLE:
    _logger.info("litmus adapter configured")
else:
    _logger.debug("litmus adapter not configured")
