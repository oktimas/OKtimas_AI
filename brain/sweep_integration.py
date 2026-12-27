"""Sweep integration for OKTIMAS.

Sweep (unverified) [459] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sweepai/sweep

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SWEEP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SWEEP_ENDPOINT = _val
        break
_SWEEP_AVAILABLE = bool(_SWEEP_ENDPOINT)
_SWEEP_IMPORT_ERROR = None if _SWEEP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Sweep adapter"
)


_logger = logging.getLogger("oktimas.sweep")


def is_sweep_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SWEEP_AVAILABLE


def sweep_memory_add(text: str, namespace: str = "sweep") -> str:
    """Store a note in the OKTIMAS memory layer under the Sweep namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sweep_memory_search(query: str, namespace: str = "sweep", k: int = 3) -> list:
    """Search OKTIMAS memory for Sweep notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sweep_get_info() -> dict:
    """Return Sweep integration info for discovery/registry."""
    return {
        "name": "Sweep",
        "repo": "https://github.com/sweepai/sweep",
        "license": "unverified",
        "kind": "adapter",
        "available": _SWEEP_AVAILABLE,
        "load_error": _SWEEP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sweep_available",
            "sweep_memory_add",
            "sweep_memory_search",
        ],
    }


__all__ = [
    "is_sweep_available",
    "sweep_memory_add",
    "sweep_memory_search",
    "sweep_get_info",
]

if _SWEEP_AVAILABLE:
    _logger.info("Sweep adapter configured")
else:
    _logger.debug("Sweep adapter not configured")
