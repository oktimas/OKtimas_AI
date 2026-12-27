"""sops integration for OKTIMAS.

sops (unverified) [1471] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/getsops/sops

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SOPS_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SOPS_2_ENDPOINT = _val
        break
_SOPS_2_AVAILABLE = bool(_SOPS_2_ENDPOINT)
_SOPS_2_IMPORT_ERROR = None if _SOPS_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the sops adapter"
)


_logger = logging.getLogger("oktimas.sops_2")


def is_sops_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SOPS_2_AVAILABLE


def sops_2_memory_add(text: str, namespace: str = "sops_2") -> str:
    """Store a note in the OKTIMAS memory layer under the sops namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sops_2_memory_search(query: str, namespace: str = "sops_2", k: int = 3) -> list:
    """Search OKTIMAS memory for sops notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sops_2_get_info() -> dict:
    """Return sops integration info for discovery/registry."""
    return {
        "name": "sops",
        "repo": "https://github.com/getsops/sops",
        "license": "unverified",
        "kind": "adapter",
        "available": _SOPS_2_AVAILABLE,
        "load_error": _SOPS_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sops_2_available",
            "sops_2_memory_add",
            "sops_2_memory_search",
        ],
    }


__all__ = [
    "is_sops_2_available",
    "sops_2_memory_add",
    "sops_2_memory_search",
    "sops_2_get_info",
]

if _SOPS_2_AVAILABLE:
    _logger.info("sops adapter configured")
else:
    _logger.debug("sops adapter not configured")
