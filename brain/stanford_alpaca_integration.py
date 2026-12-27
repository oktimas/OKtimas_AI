"""stanford_alpaca integration for OKTIMAS.

stanford_alpaca (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tatsu-lab/stanford_alpaca

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STANFORD_ALPACA_URL',)
_STANFORD_ALPACA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STANFORD_ALPACA_ENDPOINT = _val
        break
_STANFORD_ALPACA_AVAILABLE = bool(_STANFORD_ALPACA_ENDPOINT)
_STANFORD_ALPACA_IMPORT_ERROR = None if _STANFORD_ALPACA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the stanford_alpaca adapter"
)


_logger = logging.getLogger("oktimas.stanford_alpaca")


def is_stanford_alpaca_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STANFORD_ALPACA_AVAILABLE


def stanford_alpaca_memory_add(text: str, namespace: str = "stanford_alpaca") -> str:
    """Store a note in the OKTIMAS memory layer under the stanford_alpaca namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def stanford_alpaca_memory_search(query: str, namespace: str = "stanford_alpaca", k: int = 3) -> list:
    """Search OKTIMAS memory for stanford_alpaca notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def stanford_alpaca_get_info() -> dict:
    """Return stanford_alpaca integration info for discovery/registry."""
    return {
        "name": "stanford_alpaca",
        "repo": "https://github.com/tatsu-lab/stanford_alpaca",
        "license": "unverified",
        "kind": "adapter",
        "available": _STANFORD_ALPACA_AVAILABLE,
        "load_error": _STANFORD_ALPACA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_stanford_alpaca_available",
            "stanford_alpaca_memory_add",
            "stanford_alpaca_memory_search",
        ],
    }


__all__ = [
    "is_stanford_alpaca_available",
    "stanford_alpaca_memory_add",
    "stanford_alpaca_memory_search",
    "stanford_alpaca_get_info",
]

if _STANFORD_ALPACA_AVAILABLE:
    _logger.info("stanford_alpaca adapter configured")
else:
    _logger.debug("stanford_alpaca adapter not configured")
