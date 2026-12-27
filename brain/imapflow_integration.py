"""ImapFlow integration for OKTIMAS.

Node IMAP client; gateway bridge.
https://github.com/postalsys/imapflow

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('IMAPFLOW_GATEWAY_URL',)
_IMAPFLOW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _IMAPFLOW_ENDPOINT = _val
        break
_IMAPFLOW_AVAILABLE = bool(_IMAPFLOW_ENDPOINT)
_IMAPFLOW_IMPORT_ERROR = None if _IMAPFLOW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ImapFlow adapter"
)


_logger = logging.getLogger("oktimas.imapflow")


def is_imapflow_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _IMAPFLOW_AVAILABLE


def imapflow_memory_add(text: str, namespace: str = "imapflow") -> str:
    """Store a note in the OKTIMAS memory layer under the ImapFlow namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def imapflow_memory_search(query: str, namespace: str = "imapflow", k: int = 3) -> list:
    """Search OKTIMAS memory for ImapFlow notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def imapflow_get_info() -> dict:
    """Return ImapFlow integration info for discovery/registry."""
    return {
        "name": "ImapFlow",
        "repo": "https://github.com/postalsys/imapflow",
        "license": "MIT",
        "kind": "adapter",
        "available": _IMAPFLOW_AVAILABLE,
        "load_error": _IMAPFLOW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_imapflow_available",
            "imapflow_memory_add",
            "imapflow_memory_search",
        ],
    }


__all__ = [
    "is_imapflow_available",
    "imapflow_memory_add",
    "imapflow_memory_search",
    "imapflow_get_info",
]

if _IMAPFLOW_AVAILABLE:
    _logger.info("ImapFlow adapter configured")
else:
    _logger.debug("ImapFlow adapter not configured")
