"""go-ethereum integration for OKTIMAS.

go-ethereum (unverified) [614] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ethereum/go-ethereum

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_GO_ETHEREUM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GO_ETHEREUM_ENDPOINT = _val
        break
_GO_ETHEREUM_AVAILABLE = bool(_GO_ETHEREUM_ENDPOINT)
_GO_ETHEREUM_IMPORT_ERROR = None if _GO_ETHEREUM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the go-ethereum adapter"
)


_logger = logging.getLogger("oktimas.go_ethereum")


def is_go_ethereum_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GO_ETHEREUM_AVAILABLE


def go_ethereum_memory_add(text: str, namespace: str = "go_ethereum") -> str:
    """Store a note in the OKTIMAS memory layer under the go-ethereum namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def go_ethereum_memory_search(query: str, namespace: str = "go_ethereum", k: int = 3) -> list:
    """Search OKTIMAS memory for go-ethereum notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def go_ethereum_get_info() -> dict:
    """Return go-ethereum integration info for discovery/registry."""
    return {
        "name": "go-ethereum",
        "repo": "https://github.com/ethereum/go-ethereum",
        "license": "unverified",
        "kind": "adapter",
        "available": _GO_ETHEREUM_AVAILABLE,
        "load_error": _GO_ETHEREUM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_go_ethereum_available",
            "go_ethereum_memory_add",
            "go_ethereum_memory_search",
        ],
    }


__all__ = [
    "is_go_ethereum_available",
    "go_ethereum_memory_add",
    "go_ethereum_memory_search",
    "go_ethereum_get_info",
]

if _GO_ETHEREUM_AVAILABLE:
    _logger.info("go-ethereum adapter configured")
else:
    _logger.debug("go-ethereum adapter not configured")
