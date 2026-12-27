"""Chain-of-Verification integration for OKTIMAS.

Chain-of-Verification (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ritun16/chain-of-verification

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHAIN_OF_VERIFICATION_URL',)
_CHAIN_OF_VERIFICATION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHAIN_OF_VERIFICATION_ENDPOINT = _val
        break
_CHAIN_OF_VERIFICATION_AVAILABLE = bool(_CHAIN_OF_VERIFICATION_ENDPOINT)
_CHAIN_OF_VERIFICATION_IMPORT_ERROR = None if _CHAIN_OF_VERIFICATION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Chain-of-Verification adapter"
)


_logger = logging.getLogger("oktimas.chain_of_verification")


def is_chain_of_verification_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHAIN_OF_VERIFICATION_AVAILABLE


def chain_of_verification_memory_add(text: str, namespace: str = "chain_of_verification") -> str:
    """Store a note in the OKTIMAS memory layer under the Chain-of-Verification namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chain_of_verification_memory_search(query: str, namespace: str = "chain_of_verification", k: int = 3) -> list:
    """Search OKTIMAS memory for Chain-of-Verification notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chain_of_verification_get_info() -> dict:
    """Return Chain-of-Verification integration info for discovery/registry."""
    return {
        "name": "Chain-of-Verification",
        "repo": "https://github.com/ritun16/chain-of-verification",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHAIN_OF_VERIFICATION_AVAILABLE,
        "load_error": _CHAIN_OF_VERIFICATION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chain_of_verification_available",
            "chain_of_verification_memory_add",
            "chain_of_verification_memory_search",
        ],
    }


__all__ = [
    "is_chain_of_verification_available",
    "chain_of_verification_memory_add",
    "chain_of_verification_memory_search",
    "chain_of_verification_get_info",
]

if _CHAIN_OF_VERIFICATION_AVAILABLE:
    _logger.info("Chain-of-Verification adapter configured")
else:
    _logger.debug("Chain-of-Verification adapter not configured")
