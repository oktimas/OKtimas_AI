"""OpenZeppelin Contracts integration for OKTIMAS.

OpenZeppelin Contracts (unverified) [618] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenZeppelin/openzeppelin-contracts

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENZEPPELIN_CONTRACTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENZEPPELIN_CONTRACTS_ENDPOINT = _val
        break
_OPENZEPPELIN_CONTRACTS_AVAILABLE = bool(_OPENZEPPELIN_CONTRACTS_ENDPOINT)
_OPENZEPPELIN_CONTRACTS_IMPORT_ERROR = None if _OPENZEPPELIN_CONTRACTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenZeppelin Contracts adapter"
)


_logger = logging.getLogger("oktimas.openzeppelin_contracts")


def is_openzeppelin_contracts_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENZEPPELIN_CONTRACTS_AVAILABLE


def openzeppelin_contracts_memory_add(text: str, namespace: str = "openzeppelin_contracts") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenZeppelin Contracts namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openzeppelin_contracts_memory_search(query: str, namespace: str = "openzeppelin_contracts", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenZeppelin Contracts notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openzeppelin_contracts_get_info() -> dict:
    """Return OpenZeppelin Contracts integration info for discovery/registry."""
    return {
        "name": "OpenZeppelin Contracts",
        "repo": "https://github.com/OpenZeppelin/openzeppelin-contracts",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENZEPPELIN_CONTRACTS_AVAILABLE,
        "load_error": _OPENZEPPELIN_CONTRACTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openzeppelin_contracts_available",
            "openzeppelin_contracts_memory_add",
            "openzeppelin_contracts_memory_search",
        ],
    }


__all__ = [
    "is_openzeppelin_contracts_available",
    "openzeppelin_contracts_memory_add",
    "openzeppelin_contracts_memory_search",
    "openzeppelin_contracts_get_info",
]

if _OPENZEPPELIN_CONTRACTS_AVAILABLE:
    _logger.info("OpenZeppelin Contracts adapter configured")
else:
    _logger.debug("OpenZeppelin Contracts adapter not configured")
