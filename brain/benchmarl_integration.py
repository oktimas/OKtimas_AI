"""BenchMARL integration for OKTIMAS.

BenchMARL (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/facebookresearch/benchmarl

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BENCHMARL_URL',)
_BENCHMARL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BENCHMARL_ENDPOINT = _val
        break
_BENCHMARL_AVAILABLE = bool(_BENCHMARL_ENDPOINT)
_BENCHMARL_IMPORT_ERROR = None if _BENCHMARL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BenchMARL adapter"
)


_logger = logging.getLogger("oktimas.benchmarl")


def is_benchmarl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BENCHMARL_AVAILABLE


def benchmarl_memory_add(text: str, namespace: str = "benchmarl") -> str:
    """Store a note in the OKTIMAS memory layer under the BenchMARL namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def benchmarl_memory_search(query: str, namespace: str = "benchmarl", k: int = 3) -> list:
    """Search OKTIMAS memory for BenchMARL notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def benchmarl_get_info() -> dict:
    """Return BenchMARL integration info for discovery/registry."""
    return {
        "name": "BenchMARL",
        "repo": "https://github.com/facebookresearch/benchmarl",
        "license": "unverified",
        "kind": "adapter",
        "available": _BENCHMARL_AVAILABLE,
        "load_error": _BENCHMARL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_benchmarl_available",
            "benchmarl_memory_add",
            "benchmarl_memory_search",
        ],
    }


__all__ = [
    "is_benchmarl_available",
    "benchmarl_memory_add",
    "benchmarl_memory_search",
    "benchmarl_get_info",
]

if _BENCHMARL_AVAILABLE:
    _logger.info("BenchMARL adapter configured")
else:
    _logger.debug("BenchMARL adapter not configured")
