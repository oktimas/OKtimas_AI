"""VCPToolBox integration for OKTIMAS.

VCPToolBox (license NOASSERTION) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lioensky/vcptoolbox

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIOENSKY_VCPTOOLBOX_URL',)
_LIOENSKY_VCPTOOLBOX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIOENSKY_VCPTOOLBOX_ENDPOINT = _val
        break
_LIOENSKY_VCPTOOLBOX_AVAILABLE = bool(_LIOENSKY_VCPTOOLBOX_ENDPOINT)
_LIOENSKY_VCPTOOLBOX_IMPORT_ERROR = None if _LIOENSKY_VCPTOOLBOX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the VCPToolBox adapter"
)


_logger = logging.getLogger("oktimas.lioensky_vcptoolbox")


def is_lioensky_vcptoolbox_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIOENSKY_VCPTOOLBOX_AVAILABLE


def lioensky_vcptoolbox_memory_add(text: str, namespace: str = "lioensky_vcptoolbox") -> str:
    """Store a note in the OKTIMAS memory layer under the VCPToolBox namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lioensky_vcptoolbox_memory_search(query: str, namespace: str = "lioensky_vcptoolbox", k: int = 3) -> list:
    """Search OKTIMAS memory for VCPToolBox notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lioensky_vcptoolbox_get_info() -> dict:
    """Return VCPToolBox integration info for discovery/registry."""
    return {
        "name": "VCPToolBox",
        "repo": "https://github.com/lioensky/vcptoolbox",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _LIOENSKY_VCPTOOLBOX_AVAILABLE,
        "load_error": _LIOENSKY_VCPTOOLBOX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lioensky_vcptoolbox_available",
            "lioensky_vcptoolbox_memory_add",
            "lioensky_vcptoolbox_memory_search",
        ],
    }


__all__ = [
    "is_lioensky_vcptoolbox_available",
    "lioensky_vcptoolbox_memory_add",
    "lioensky_vcptoolbox_memory_search",
    "lioensky_vcptoolbox_get_info",
]

if _LIOENSKY_VCPTOOLBOX_AVAILABLE:
    _logger.info("VCPToolBox adapter configured")
else:
    _logger.debug("VCPToolBox adapter not configured")
