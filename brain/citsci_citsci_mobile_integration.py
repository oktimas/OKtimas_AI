"""CitSci/citsci-mobile integration for OKTIMAS.

CitSci/citsci-mobile (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/CitSci/citsci-mobile

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CITSCI_CITSCI_MOBILE_URL',)
_CITSCI_CITSCI_MOBILE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CITSCI_CITSCI_MOBILE_ENDPOINT = _val
        break
_CITSCI_CITSCI_MOBILE_AVAILABLE = bool(_CITSCI_CITSCI_MOBILE_ENDPOINT)
_CITSCI_CITSCI_MOBILE_IMPORT_ERROR = None if _CITSCI_CITSCI_MOBILE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CitSci/citsci-mobile adapter"
)


_logger = logging.getLogger("oktimas.citsci_citsci_mobile")


def is_citsci_citsci_mobile_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CITSCI_CITSCI_MOBILE_AVAILABLE


def citsci_citsci_mobile_memory_add(text: str, namespace: str = "citsci_citsci_mobile") -> str:
    """Store a note in the OKTIMAS memory layer under the CitSci/citsci-mobile namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def citsci_citsci_mobile_memory_search(query: str, namespace: str = "citsci_citsci_mobile", k: int = 3) -> list:
    """Search OKTIMAS memory for CitSci/citsci-mobile notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def citsci_citsci_mobile_get_info() -> dict:
    """Return CitSci/citsci-mobile integration info for discovery/registry."""
    return {
        "name": "CitSci/citsci-mobile",
        "repo": "https://github.com/CitSci/citsci-mobile",
        "license": "unverified",
        "kind": "adapter",
        "available": _CITSCI_CITSCI_MOBILE_AVAILABLE,
        "load_error": _CITSCI_CITSCI_MOBILE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_citsci_citsci_mobile_available",
            "citsci_citsci_mobile_memory_add",
            "citsci_citsci_mobile_memory_search",
        ],
    }


__all__ = [
    "is_citsci_citsci_mobile_available",
    "citsci_citsci_mobile_memory_add",
    "citsci_citsci_mobile_memory_search",
    "citsci_citsci_mobile_get_info",
]

if _CITSCI_CITSCI_MOBILE_AVAILABLE:
    _logger.info("CitSci/citsci-mobile adapter configured")
else:
    _logger.debug("CitSci/citsci-mobile adapter not configured")
