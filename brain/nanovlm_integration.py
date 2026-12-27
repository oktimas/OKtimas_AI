"""nanoVLM integration for OKTIMAS.

nanoVLM (unverified) [110] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/huggingface/nanoVLM

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NANOVLM_URL',)
_NANOVLM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NANOVLM_ENDPOINT = _val
        break
_NANOVLM_AVAILABLE = bool(_NANOVLM_ENDPOINT)
_NANOVLM_IMPORT_ERROR = None if _NANOVLM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nanoVLM adapter"
)


_logger = logging.getLogger("oktimas.nanovlm")


def is_nanovlm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NANOVLM_AVAILABLE


def nanovlm_memory_add(text: str, namespace: str = "nanovlm") -> str:
    """Store a note in the OKTIMAS memory layer under the nanoVLM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nanovlm_memory_search(query: str, namespace: str = "nanovlm", k: int = 3) -> list:
    """Search OKTIMAS memory for nanoVLM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nanovlm_get_info() -> dict:
    """Return nanoVLM integration info for discovery/registry."""
    return {
        "name": "nanoVLM",
        "repo": "https://github.com/huggingface/nanoVLM",
        "license": "unverified",
        "kind": "adapter",
        "available": _NANOVLM_AVAILABLE,
        "load_error": _NANOVLM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nanovlm_available",
            "nanovlm_memory_add",
            "nanovlm_memory_search",
        ],
    }


__all__ = [
    "is_nanovlm_available",
    "nanovlm_memory_add",
    "nanovlm_memory_search",
    "nanovlm_get_info",
]

if _NANOVLM_AVAILABLE:
    _logger.info("nanoVLM adapter configured")
else:
    _logger.debug("nanoVLM adapter not configured")
