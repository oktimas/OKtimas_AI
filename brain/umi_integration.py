"""UMI integration for OKTIMAS.

UMI (unverified) [518] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/real-stanford/universal_manipulation_interface

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UMI_URL',)
_UMI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UMI_ENDPOINT = _val
        break
_UMI_AVAILABLE = bool(_UMI_ENDPOINT)
_UMI_IMPORT_ERROR = None if _UMI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the UMI adapter"
)


_logger = logging.getLogger("oktimas.umi")


def is_umi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UMI_AVAILABLE


def umi_memory_add(text: str, namespace: str = "umi") -> str:
    """Store a note in the OKTIMAS memory layer under the UMI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def umi_memory_search(query: str, namespace: str = "umi", k: int = 3) -> list:
    """Search OKTIMAS memory for UMI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def umi_get_info() -> dict:
    """Return UMI integration info for discovery/registry."""
    return {
        "name": "UMI",
        "repo": "https://github.com/real-stanford/universal_manipulation_interface",
        "license": "unverified",
        "kind": "adapter",
        "available": _UMI_AVAILABLE,
        "load_error": _UMI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_umi_available",
            "umi_memory_add",
            "umi_memory_search",
        ],
    }


__all__ = [
    "is_umi_available",
    "umi_memory_add",
    "umi_memory_search",
    "umi_get_info",
]

if _UMI_AVAILABLE:
    _logger.info("UMI adapter configured")
else:
    _logger.debug("UMI adapter not configured")
