"""QuantDinger integration for OKTIMAS.

QuantDinger (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openbyteinc/quantdinger

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('QUANTDINGER_URL',)
_QUANTDINGER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QUANTDINGER_ENDPOINT = _val
        break
_QUANTDINGER_AVAILABLE = bool(_QUANTDINGER_ENDPOINT)
_QUANTDINGER_IMPORT_ERROR = None if _QUANTDINGER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the QuantDinger adapter"
)


_logger = logging.getLogger("oktimas.quantdinger")


def is_quantdinger_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QUANTDINGER_AVAILABLE


def quantdinger_memory_add(text: str, namespace: str = "quantdinger") -> str:
    """Store a note in the OKTIMAS memory layer under the QuantDinger namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def quantdinger_memory_search(query: str, namespace: str = "quantdinger", k: int = 3) -> list:
    """Search OKTIMAS memory for QuantDinger notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def quantdinger_get_info() -> dict:
    """Return QuantDinger integration info for discovery/registry."""
    return {
        "name": "QuantDinger",
        "repo": "https://github.com/openbyteinc/quantdinger",
        "license": "unverified",
        "kind": "adapter",
        "available": _QUANTDINGER_AVAILABLE,
        "load_error": _QUANTDINGER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_quantdinger_available",
            "quantdinger_memory_add",
            "quantdinger_memory_search",
        ],
    }


__all__ = [
    "is_quantdinger_available",
    "quantdinger_memory_add",
    "quantdinger_memory_search",
    "quantdinger_get_info",
]

if _QUANTDINGER_AVAILABLE:
    _logger.info("QuantDinger adapter configured")
else:
    _logger.debug("QuantDinger adapter not configured")
