"""Falco integration for OKTIMAS.

Runtime security events bridge.
https://github.com/falcosecurity/falco

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FALCO_URL',)
_FALCO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FALCO_ENDPOINT = _val
        break
_FALCO_AVAILABLE = bool(_FALCO_ENDPOINT)
_FALCO_IMPORT_ERROR = None if _FALCO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Falco adapter"
)


_logger = logging.getLogger("oktimas.falco")


def is_falco_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FALCO_AVAILABLE


def falco_memory_add(text: str, namespace: str = "falco") -> str:
    """Store a note in the OKTIMAS memory layer under the Falco namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def falco_memory_search(query: str, namespace: str = "falco", k: int = 3) -> list:
    """Search OKTIMAS memory for Falco notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def falco_get_info() -> dict:
    """Return Falco integration info for discovery/registry."""
    return {
        "name": "Falco",
        "repo": "https://github.com/falcosecurity/falco",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _FALCO_AVAILABLE,
        "load_error": _FALCO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_falco_available",
            "falco_memory_add",
            "falco_memory_search",
        ],
    }


__all__ = [
    "is_falco_available",
    "falco_memory_add",
    "falco_memory_search",
    "falco_get_info",
]

if _FALCO_AVAILABLE:
    _logger.info("Falco adapter configured")
else:
    _logger.debug("Falco adapter not configured")
