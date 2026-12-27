"""CitSci/citsci integration for OKTIMAS.

CitSci/citsci (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/CitSci/citsci

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CITSCI_CITSCI_URL',)
_CITSCI_CITSCI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CITSCI_CITSCI_ENDPOINT = _val
        break
_CITSCI_CITSCI_AVAILABLE = bool(_CITSCI_CITSCI_ENDPOINT)
_CITSCI_CITSCI_IMPORT_ERROR = None if _CITSCI_CITSCI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CitSci/citsci adapter"
)


_logger = logging.getLogger("oktimas.citsci_citsci")


def is_citsci_citsci_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CITSCI_CITSCI_AVAILABLE


def citsci_citsci_memory_add(text: str, namespace: str = "citsci_citsci") -> str:
    """Store a note in the OKTIMAS memory layer under the CitSci/citsci namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def citsci_citsci_memory_search(query: str, namespace: str = "citsci_citsci", k: int = 3) -> list:
    """Search OKTIMAS memory for CitSci/citsci notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def citsci_citsci_get_info() -> dict:
    """Return CitSci/citsci integration info for discovery/registry."""
    return {
        "name": "CitSci/citsci",
        "repo": "https://github.com/CitSci/citsci",
        "license": "unverified",
        "kind": "adapter",
        "available": _CITSCI_CITSCI_AVAILABLE,
        "load_error": _CITSCI_CITSCI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_citsci_citsci_available",
            "citsci_citsci_memory_add",
            "citsci_citsci_memory_search",
        ],
    }


__all__ = [
    "is_citsci_citsci_available",
    "citsci_citsci_memory_add",
    "citsci_citsci_memory_search",
    "citsci_citsci_get_info",
]

if _CITSCI_CITSCI_AVAILABLE:
    _logger.info("CitSci/citsci adapter configured")
else:
    _logger.debug("CitSci/citsci adapter not configured")
