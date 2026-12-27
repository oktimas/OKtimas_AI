"""Solidity integration for OKTIMAS.

Solidity (unverified) [615] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/argotorg/solidity

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SOLIDITY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SOLIDITY_ENDPOINT = _val
        break
_SOLIDITY_AVAILABLE = bool(_SOLIDITY_ENDPOINT)
_SOLIDITY_IMPORT_ERROR = None if _SOLIDITY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Solidity adapter"
)


_logger = logging.getLogger("oktimas.solidity")


def is_solidity_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SOLIDITY_AVAILABLE


def solidity_memory_add(text: str, namespace: str = "solidity") -> str:
    """Store a note in the OKTIMAS memory layer under the Solidity namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def solidity_memory_search(query: str, namespace: str = "solidity", k: int = 3) -> list:
    """Search OKTIMAS memory for Solidity notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def solidity_get_info() -> dict:
    """Return Solidity integration info for discovery/registry."""
    return {
        "name": "Solidity",
        "repo": "https://github.com/argotorg/solidity",
        "license": "unverified",
        "kind": "adapter",
        "available": _SOLIDITY_AVAILABLE,
        "load_error": _SOLIDITY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_solidity_available",
            "solidity_memory_add",
            "solidity_memory_search",
        ],
    }


__all__ = [
    "is_solidity_available",
    "solidity_memory_add",
    "solidity_memory_search",
    "solidity_get_info",
]

if _SOLIDITY_AVAILABLE:
    _logger.info("Solidity adapter configured")
else:
    _logger.debug("Solidity adapter not configured")
