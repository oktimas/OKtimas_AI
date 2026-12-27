"""ADR integration for OKTIMAS.

ADR (Apache-2.0) [125] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/uber/ADR

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ADR_URL',)
_ADR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ADR_ENDPOINT = _val
        break
_ADR_AVAILABLE = bool(_ADR_ENDPOINT)
_ADR_IMPORT_ERROR = None if _ADR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ADR adapter"
)


_logger = logging.getLogger("oktimas.adr")


def is_adr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ADR_AVAILABLE


def adr_memory_add(text: str, namespace: str = "adr") -> str:
    """Store a note in the OKTIMAS memory layer under the ADR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def adr_memory_search(query: str, namespace: str = "adr", k: int = 3) -> list:
    """Search OKTIMAS memory for ADR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def adr_get_info() -> dict:
    """Return ADR integration info for discovery/registry."""
    return {
        "name": "ADR",
        "repo": "https://github.com/uber/ADR",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _ADR_AVAILABLE,
        "load_error": _ADR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_adr_available",
            "adr_memory_add",
            "adr_memory_search",
        ],
    }


__all__ = [
    "is_adr_available",
    "adr_memory_add",
    "adr_memory_search",
    "adr_get_info",
]

if _ADR_AVAILABLE:
    _logger.info("ADR adapter configured")
else:
    _logger.debug("ADR adapter not configured")
