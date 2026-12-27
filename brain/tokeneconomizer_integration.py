"""TokenEconomizer integration for OKTIMAS.

TokenEconomizer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/TokenEconomizer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TOKENECONOMIZER_URL',)
_TOKENECONOMIZER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TOKENECONOMIZER_ENDPOINT = _val
        break
_TOKENECONOMIZER_AVAILABLE = bool(_TOKENECONOMIZER_ENDPOINT)
_TOKENECONOMIZER_IMPORT_ERROR = None if _TOKENECONOMIZER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TokenEconomizer adapter"
)


_logger = logging.getLogger("oktimas.tokeneconomizer")


def is_tokeneconomizer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TOKENECONOMIZER_AVAILABLE


def tokeneconomizer_memory_add(text: str, namespace: str = "tokeneconomizer") -> str:
    """Store a note in the OKTIMAS memory layer under the TokenEconomizer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tokeneconomizer_memory_search(query: str, namespace: str = "tokeneconomizer", k: int = 3) -> list:
    """Search OKTIMAS memory for TokenEconomizer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tokeneconomizer_get_info() -> dict:
    """Return TokenEconomizer integration info for discovery/registry."""
    return {
        "name": "TokenEconomizer",
        "repo": "https://github.com/microsoft/TokenEconomizer",
        "license": "unverified",
        "kind": "adapter",
        "available": _TOKENECONOMIZER_AVAILABLE,
        "load_error": _TOKENECONOMIZER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tokeneconomizer_available",
            "tokeneconomizer_memory_add",
            "tokeneconomizer_memory_search",
        ],
    }


__all__ = [
    "is_tokeneconomizer_available",
    "tokeneconomizer_memory_add",
    "tokeneconomizer_memory_search",
    "tokeneconomizer_get_info",
]

if _TOKENECONOMIZER_AVAILABLE:
    _logger.info("TokenEconomizer adapter configured")
else:
    _logger.debug("TokenEconomizer adapter not configured")
