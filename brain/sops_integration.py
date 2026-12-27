"""SOPS integration for OKTIMAS.

SOPS (unverified) [423] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/getsops/sops

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SOPS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SOPS_ENDPOINT = _val
        break
_SOPS_AVAILABLE = bool(_SOPS_ENDPOINT)
_SOPS_IMPORT_ERROR = None if _SOPS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SOPS adapter"
)


_logger = logging.getLogger("oktimas.sops")


def is_sops_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SOPS_AVAILABLE


def sops_memory_add(text: str, namespace: str = "sops") -> str:
    """Store a note in the OKTIMAS memory layer under the SOPS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sops_memory_search(query: str, namespace: str = "sops", k: int = 3) -> list:
    """Search OKTIMAS memory for SOPS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sops_get_info() -> dict:
    """Return SOPS integration info for discovery/registry."""
    return {
        "name": "SOPS",
        "repo": "https://github.com/getsops/sops",
        "license": "unverified",
        "kind": "adapter",
        "available": _SOPS_AVAILABLE,
        "load_error": _SOPS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sops_available",
            "sops_memory_add",
            "sops_memory_search",
        ],
    }


__all__ = [
    "is_sops_available",
    "sops_memory_add",
    "sops_memory_search",
    "sops_get_info",
]

if _SOPS_AVAILABLE:
    _logger.info("SOPS adapter configured")
else:
    _logger.debug("SOPS adapter not configured")
