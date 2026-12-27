"""PAIR integration for OKTIMAS.

PAIR (unverified) [473] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/patrickrchao/JailbreakingLLMs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PAIR_URL',)
_PAIR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PAIR_ENDPOINT = _val
        break
_PAIR_AVAILABLE = bool(_PAIR_ENDPOINT)
_PAIR_IMPORT_ERROR = None if _PAIR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PAIR adapter"
)


_logger = logging.getLogger("oktimas.pair")


def is_pair_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PAIR_AVAILABLE


def pair_memory_add(text: str, namespace: str = "pair") -> str:
    """Store a note in the OKTIMAS memory layer under the PAIR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pair_memory_search(query: str, namespace: str = "pair", k: int = 3) -> list:
    """Search OKTIMAS memory for PAIR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pair_get_info() -> dict:
    """Return PAIR integration info for discovery/registry."""
    return {
        "name": "PAIR",
        "repo": "https://github.com/patrickrchao/JailbreakingLLMs",
        "license": "unverified",
        "kind": "adapter",
        "available": _PAIR_AVAILABLE,
        "load_error": _PAIR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pair_available",
            "pair_memory_add",
            "pair_memory_search",
        ],
    }


__all__ = [
    "is_pair_available",
    "pair_memory_add",
    "pair_memory_search",
    "pair_get_info",
]

if _PAIR_AVAILABLE:
    _logger.info("PAIR adapter configured")
else:
    _logger.debug("PAIR adapter not configured")
