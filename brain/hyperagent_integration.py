"""HyperAgent integration for OKTIMAS.

HyperAgent (unverified) [28] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hyperbrowserai/HyperAgent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HYPERAGENT_URL',)
_HYPERAGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HYPERAGENT_ENDPOINT = _val
        break
_HYPERAGENT_AVAILABLE = bool(_HYPERAGENT_ENDPOINT)
_HYPERAGENT_IMPORT_ERROR = None if _HYPERAGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the HyperAgent adapter"
)


_logger = logging.getLogger("oktimas.hyperagent")


def is_hyperagent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HYPERAGENT_AVAILABLE


def hyperagent_memory_add(text: str, namespace: str = "hyperagent") -> str:
    """Store a note in the OKTIMAS memory layer under the HyperAgent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hyperagent_memory_search(query: str, namespace: str = "hyperagent", k: int = 3) -> list:
    """Search OKTIMAS memory for HyperAgent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hyperagent_get_info() -> dict:
    """Return HyperAgent integration info for discovery/registry."""
    return {
        "name": "HyperAgent",
        "repo": "https://github.com/hyperbrowserai/HyperAgent",
        "license": "unverified",
        "kind": "adapter",
        "available": _HYPERAGENT_AVAILABLE,
        "load_error": _HYPERAGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hyperagent_available",
            "hyperagent_memory_add",
            "hyperagent_memory_search",
        ],
    }


__all__ = [
    "is_hyperagent_available",
    "hyperagent_memory_add",
    "hyperagent_memory_search",
    "hyperagent_get_info",
]

if _HYPERAGENT_AVAILABLE:
    _logger.info("HyperAgent adapter configured")
else:
    _logger.debug("HyperAgent adapter not configured")
