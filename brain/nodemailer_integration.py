"""Nodemailer integration for OKTIMAS.

Node.js SMTP sender; local bridge endpoint.
https://github.com/nodemailer/nodemailer

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NODEMAILER_GATEWAY_URL',)
_NODEMAILER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NODEMAILER_ENDPOINT = _val
        break
_NODEMAILER_AVAILABLE = bool(_NODEMAILER_ENDPOINT)
_NODEMAILER_IMPORT_ERROR = None if _NODEMAILER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Nodemailer adapter"
)


_logger = logging.getLogger("oktimas.nodemailer")


def is_nodemailer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NODEMAILER_AVAILABLE


def nodemailer_memory_add(text: str, namespace: str = "nodemailer") -> str:
    """Store a note in the OKTIMAS memory layer under the Nodemailer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nodemailer_memory_search(query: str, namespace: str = "nodemailer", k: int = 3) -> list:
    """Search OKTIMAS memory for Nodemailer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nodemailer_get_info() -> dict:
    """Return Nodemailer integration info for discovery/registry."""
    return {
        "name": "Nodemailer",
        "repo": "https://github.com/nodemailer/nodemailer",
        "license": "MIT",
        "kind": "adapter",
        "available": _NODEMAILER_AVAILABLE,
        "load_error": _NODEMAILER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nodemailer_available",
            "nodemailer_memory_add",
            "nodemailer_memory_search",
        ],
    }


__all__ = [
    "is_nodemailer_available",
    "nodemailer_memory_add",
    "nodemailer_memory_search",
    "nodemailer_get_info",
]

if _NODEMAILER_AVAILABLE:
    _logger.info("Nodemailer adapter configured")
else:
    _logger.debug("Nodemailer adapter not configured")
