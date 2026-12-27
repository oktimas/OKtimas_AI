"""iovisor/bcc integration for OKTIMAS.

iovisor/bcc (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/iovisor/bcc

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('IOVISOR_BCC_URL',)
_IOVISOR_BCC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _IOVISOR_BCC_ENDPOINT = _val
        break
_IOVISOR_BCC_AVAILABLE = bool(_IOVISOR_BCC_ENDPOINT)
_IOVISOR_BCC_IMPORT_ERROR = None if _IOVISOR_BCC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the iovisor/bcc adapter"
)


_logger = logging.getLogger("oktimas.iovisor_bcc")


def is_iovisor_bcc_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _IOVISOR_BCC_AVAILABLE


def iovisor_bcc_memory_add(text: str, namespace: str = "iovisor_bcc") -> str:
    """Store a note in the OKTIMAS memory layer under the iovisor/bcc namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def iovisor_bcc_memory_search(query: str, namespace: str = "iovisor_bcc", k: int = 3) -> list:
    """Search OKTIMAS memory for iovisor/bcc notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def iovisor_bcc_get_info() -> dict:
    """Return iovisor/bcc integration info for discovery/registry."""
    return {
        "name": "iovisor/bcc",
        "repo": "https://github.com/iovisor/bcc",
        "license": "unverified",
        "kind": "adapter",
        "available": _IOVISOR_BCC_AVAILABLE,
        "load_error": _IOVISOR_BCC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_iovisor_bcc_available",
            "iovisor_bcc_memory_add",
            "iovisor_bcc_memory_search",
        ],
    }


__all__ = [
    "is_iovisor_bcc_available",
    "iovisor_bcc_memory_add",
    "iovisor_bcc_memory_search",
    "iovisor_bcc_get_info",
]

if _IOVISOR_BCC_AVAILABLE:
    _logger.info("iovisor/bcc adapter configured")
else:
    _logger.debug("iovisor/bcc adapter not configured")
