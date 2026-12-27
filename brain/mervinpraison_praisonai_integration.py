"""PraisonAI integration for OKTIMAS.

PraisonAI (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mervinpraison/praisonai

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MERVINPRAISON_PRAISONAI_URL',)
_MERVINPRAISON_PRAISONAI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MERVINPRAISON_PRAISONAI_ENDPOINT = _val
        break
_MERVINPRAISON_PRAISONAI_AVAILABLE = bool(_MERVINPRAISON_PRAISONAI_ENDPOINT)
_MERVINPRAISON_PRAISONAI_IMPORT_ERROR = None if _MERVINPRAISON_PRAISONAI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PraisonAI adapter"
)


_logger = logging.getLogger("oktimas.mervinpraison_praisonai")


def is_mervinpraison_praisonai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MERVINPRAISON_PRAISONAI_AVAILABLE


def mervinpraison_praisonai_memory_add(text: str, namespace: str = "mervinpraison_praisonai") -> str:
    """Store a note in the OKTIMAS memory layer under the PraisonAI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mervinpraison_praisonai_memory_search(query: str, namespace: str = "mervinpraison_praisonai", k: int = 3) -> list:
    """Search OKTIMAS memory for PraisonAI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mervinpraison_praisonai_get_info() -> dict:
    """Return PraisonAI integration info for discovery/registry."""
    return {
        "name": "PraisonAI",
        "repo": "https://github.com/mervinpraison/praisonai",
        "license": "MIT",
        "kind": "adapter",
        "available": _MERVINPRAISON_PRAISONAI_AVAILABLE,
        "load_error": _MERVINPRAISON_PRAISONAI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mervinpraison_praisonai_available",
            "mervinpraison_praisonai_memory_add",
            "mervinpraison_praisonai_memory_search",
        ],
    }


__all__ = [
    "is_mervinpraison_praisonai_available",
    "mervinpraison_praisonai_memory_add",
    "mervinpraison_praisonai_memory_search",
    "mervinpraison_praisonai_get_info",
]

if _MERVINPRAISON_PRAISONAI_AVAILABLE:
    _logger.info("PraisonAI adapter configured")
else:
    _logger.debug("PraisonAI adapter not configured")
