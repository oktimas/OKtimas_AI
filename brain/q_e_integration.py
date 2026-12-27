"""Quantum ESPRESSO integration for OKTIMAS.

Quantum ESPRESSO (unverified) [986] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/QEF/q-e

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_Q_E_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _Q_E_ENDPOINT = _val
        break
_Q_E_AVAILABLE = bool(_Q_E_ENDPOINT)
_Q_E_IMPORT_ERROR = None if _Q_E_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Quantum ESPRESSO adapter"
)


_logger = logging.getLogger("oktimas.q_e")


def is_q_e_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _Q_E_AVAILABLE


def q_e_memory_add(text: str, namespace: str = "q_e") -> str:
    """Store a note in the OKTIMAS memory layer under the Quantum ESPRESSO namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def q_e_memory_search(query: str, namespace: str = "q_e", k: int = 3) -> list:
    """Search OKTIMAS memory for Quantum ESPRESSO notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def q_e_get_info() -> dict:
    """Return Quantum ESPRESSO integration info for discovery/registry."""
    return {
        "name": "Quantum ESPRESSO",
        "repo": "https://github.com/QEF/q-e",
        "license": "unverified",
        "kind": "adapter",
        "available": _Q_E_AVAILABLE,
        "load_error": _Q_E_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_q_e_available",
            "q_e_memory_add",
            "q_e_memory_search",
        ],
    }


__all__ = [
    "is_q_e_available",
    "q_e_memory_add",
    "q_e_memory_search",
    "q_e_get_info",
]

if _Q_E_AVAILABLE:
    _logger.info("Quantum ESPRESSO adapter configured")
else:
    _logger.debug("Quantum ESPRESSO adapter not configured")
