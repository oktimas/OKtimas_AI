"""k-dense-byok integration for OKTIMAS.

k-dense-byok (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/K-Dense-AI/k-dense-byok

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('K_DENSE_BYOK_URL',)
_K_DENSE_BYOK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _K_DENSE_BYOK_ENDPOINT = _val
        break
_K_DENSE_BYOK_AVAILABLE = bool(_K_DENSE_BYOK_ENDPOINT)
_K_DENSE_BYOK_IMPORT_ERROR = None if _K_DENSE_BYOK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the k-dense-byok adapter"
)


_logger = logging.getLogger("oktimas.k_dense_byok")


def is_k_dense_byok_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _K_DENSE_BYOK_AVAILABLE


def k_dense_byok_memory_add(text: str, namespace: str = "k_dense_byok") -> str:
    """Store a note in the OKTIMAS memory layer under the k-dense-byok namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def k_dense_byok_memory_search(query: str, namespace: str = "k_dense_byok", k: int = 3) -> list:
    """Search OKTIMAS memory for k-dense-byok notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def k_dense_byok_get_info() -> dict:
    """Return k-dense-byok integration info for discovery/registry."""
    return {
        "name": "k-dense-byok",
        "repo": "https://github.com/K-Dense-AI/k-dense-byok",
        "license": "unverified",
        "kind": "adapter",
        "available": _K_DENSE_BYOK_AVAILABLE,
        "load_error": _K_DENSE_BYOK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_k_dense_byok_available",
            "k_dense_byok_memory_add",
            "k_dense_byok_memory_search",
        ],
    }


__all__ = [
    "is_k_dense_byok_available",
    "k_dense_byok_memory_add",
    "k_dense_byok_memory_search",
    "k_dense_byok_get_info",
]

if _K_DENSE_BYOK_AVAILABLE:
    _logger.info("k-dense-byok adapter configured")
else:
    _logger.debug("k-dense-byok adapter not configured")
