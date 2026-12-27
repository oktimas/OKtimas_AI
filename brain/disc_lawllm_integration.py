"""DISC-LawLLM integration for OKTIMAS.

DISC-LawLLM (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fudandisc/disc-lawllm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DISC_LAWLLM_URL',)
_DISC_LAWLLM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DISC_LAWLLM_ENDPOINT = _val
        break
_DISC_LAWLLM_AVAILABLE = bool(_DISC_LAWLLM_ENDPOINT)
_DISC_LAWLLM_IMPORT_ERROR = None if _DISC_LAWLLM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DISC-LawLLM adapter"
)


_logger = logging.getLogger("oktimas.disc_lawllm")


def is_disc_lawllm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DISC_LAWLLM_AVAILABLE


def disc_lawllm_memory_add(text: str, namespace: str = "disc_lawllm") -> str:
    """Store a note in the OKTIMAS memory layer under the DISC-LawLLM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def disc_lawllm_memory_search(query: str, namespace: str = "disc_lawllm", k: int = 3) -> list:
    """Search OKTIMAS memory for DISC-LawLLM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def disc_lawllm_get_info() -> dict:
    """Return DISC-LawLLM integration info for discovery/registry."""
    return {
        "name": "DISC-LawLLM",
        "repo": "https://github.com/fudandisc/disc-lawllm",
        "license": "unverified",
        "kind": "adapter",
        "available": _DISC_LAWLLM_AVAILABLE,
        "load_error": _DISC_LAWLLM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_disc_lawllm_available",
            "disc_lawllm_memory_add",
            "disc_lawllm_memory_search",
        ],
    }


__all__ = [
    "is_disc_lawllm_available",
    "disc_lawllm_memory_add",
    "disc_lawllm_memory_search",
    "disc_lawllm_get_info",
]

if _DISC_LAWLLM_AVAILABLE:
    _logger.info("DISC-LawLLM adapter configured")
else:
    _logger.debug("DISC-LawLLM adapter not configured")
