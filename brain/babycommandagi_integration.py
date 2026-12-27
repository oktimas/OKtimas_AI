"""BabyCommandAGI integration for OKTIMAS.

BabyCommandAGI (MIT) [71] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/saten-private/BabyCommandAGI

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BABYCOMMANDAGI_URL',)
_BABYCOMMANDAGI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BABYCOMMANDAGI_ENDPOINT = _val
        break
_BABYCOMMANDAGI_AVAILABLE = bool(_BABYCOMMANDAGI_ENDPOINT)
_BABYCOMMANDAGI_IMPORT_ERROR = None if _BABYCOMMANDAGI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BabyCommandAGI adapter"
)


_logger = logging.getLogger("oktimas.babycommandagi")


def is_babycommandagi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BABYCOMMANDAGI_AVAILABLE


def babycommandagi_memory_add(text: str, namespace: str = "babycommandagi") -> str:
    """Store a note in the OKTIMAS memory layer under the BabyCommandAGI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def babycommandagi_memory_search(query: str, namespace: str = "babycommandagi", k: int = 3) -> list:
    """Search OKTIMAS memory for BabyCommandAGI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def babycommandagi_get_info() -> dict:
    """Return BabyCommandAGI integration info for discovery/registry."""
    return {
        "name": "BabyCommandAGI",
        "repo": "https://github.com/saten-private/BabyCommandAGI",
        "license": "MIT",
        "kind": "adapter",
        "available": _BABYCOMMANDAGI_AVAILABLE,
        "load_error": _BABYCOMMANDAGI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_babycommandagi_available",
            "babycommandagi_memory_add",
            "babycommandagi_memory_search",
        ],
    }


__all__ = [
    "is_babycommandagi_available",
    "babycommandagi_memory_add",
    "babycommandagi_memory_search",
    "babycommandagi_get_info",
]

if _BABYCOMMANDAGI_AVAILABLE:
    _logger.info("BabyCommandAGI adapter configured")
else:
    _logger.debug("BabyCommandAGI adapter not configured")
