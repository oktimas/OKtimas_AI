"""CommonGround Kernel integration for OKTIMAS.

CommonGround Kernel (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/commonground/common-ground-kernel

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COMMONGROUND_KERNEL_URL',)
_COMMONGROUND_KERNEL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COMMONGROUND_KERNEL_ENDPOINT = _val
        break
_COMMONGROUND_KERNEL_AVAILABLE = bool(_COMMONGROUND_KERNEL_ENDPOINT)
_COMMONGROUND_KERNEL_IMPORT_ERROR = None if _COMMONGROUND_KERNEL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CommonGround Kernel adapter"
)


_logger = logging.getLogger("oktimas.commonground_kernel")


def is_commonground_kernel_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COMMONGROUND_KERNEL_AVAILABLE


def commonground_kernel_memory_add(text: str, namespace: str = "commonground_kernel") -> str:
    """Store a note in the OKTIMAS memory layer under the CommonGround Kernel namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def commonground_kernel_memory_search(query: str, namespace: str = "commonground_kernel", k: int = 3) -> list:
    """Search OKTIMAS memory for CommonGround Kernel notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def commonground_kernel_get_info() -> dict:
    """Return CommonGround Kernel integration info for discovery/registry."""
    return {
        "name": "CommonGround Kernel",
        "repo": "https://github.com/commonground/common-ground-kernel",
        "license": "unverified",
        "kind": "adapter",
        "available": _COMMONGROUND_KERNEL_AVAILABLE,
        "load_error": _COMMONGROUND_KERNEL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_commonground_kernel_available",
            "commonground_kernel_memory_add",
            "commonground_kernel_memory_search",
        ],
    }


__all__ = [
    "is_commonground_kernel_available",
    "commonground_kernel_memory_add",
    "commonground_kernel_memory_search",
    "commonground_kernel_get_info",
]

if _COMMONGROUND_KERNEL_AVAILABLE:
    _logger.info("CommonGround Kernel adapter configured")
else:
    _logger.debug("CommonGround Kernel adapter not configured")
