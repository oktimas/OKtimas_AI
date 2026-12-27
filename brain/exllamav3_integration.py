"""ExLlamaV3 integration for OKTIMAS.

ExLlamaV3 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/turboderp-org/exllamav3

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EXLLAMAV3_URL',)
_EXLLAMAV3_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EXLLAMAV3_ENDPOINT = _val
        break
_EXLLAMAV3_AVAILABLE = bool(_EXLLAMAV3_ENDPOINT)
_EXLLAMAV3_IMPORT_ERROR = None if _EXLLAMAV3_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ExLlamaV3 adapter"
)


_logger = logging.getLogger("oktimas.exllamav3")


def is_exllamav3_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EXLLAMAV3_AVAILABLE


def exllamav3_memory_add(text: str, namespace: str = "exllamav3") -> str:
    """Store a note in the OKTIMAS memory layer under the ExLlamaV3 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def exllamav3_memory_search(query: str, namespace: str = "exllamav3", k: int = 3) -> list:
    """Search OKTIMAS memory for ExLlamaV3 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def exllamav3_get_info() -> dict:
    """Return ExLlamaV3 integration info for discovery/registry."""
    return {
        "name": "ExLlamaV3",
        "repo": "https://github.com/turboderp-org/exllamav3",
        "license": "unverified",
        "kind": "adapter",
        "available": _EXLLAMAV3_AVAILABLE,
        "load_error": _EXLLAMAV3_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_exllamav3_available",
            "exllamav3_memory_add",
            "exllamav3_memory_search",
        ],
    }


__all__ = [
    "is_exllamav3_available",
    "exllamav3_memory_add",
    "exllamav3_memory_search",
    "exllamav3_get_info",
]

if _EXLLAMAV3_AVAILABLE:
    _logger.info("ExLlamaV3 adapter configured")
else:
    _logger.debug("ExLlamaV3 adapter not configured")
