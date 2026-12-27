"""Claws-Mail/claws integration for OKTIMAS.

Claws-Mail/claws (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Claws-Mail/claws

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLAWS_MAIL_CLAWS_URL',)
_CLAWS_MAIL_CLAWS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLAWS_MAIL_CLAWS_ENDPOINT = _val
        break
_CLAWS_MAIL_CLAWS_AVAILABLE = bool(_CLAWS_MAIL_CLAWS_ENDPOINT)
_CLAWS_MAIL_CLAWS_IMPORT_ERROR = None if _CLAWS_MAIL_CLAWS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Claws-Mail/claws adapter"
)


_logger = logging.getLogger("oktimas.claws_mail_claws")


def is_claws_mail_claws_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLAWS_MAIL_CLAWS_AVAILABLE


def claws_mail_claws_memory_add(text: str, namespace: str = "claws_mail_claws") -> str:
    """Store a note in the OKTIMAS memory layer under the Claws-Mail/claws namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def claws_mail_claws_memory_search(query: str, namespace: str = "claws_mail_claws", k: int = 3) -> list:
    """Search OKTIMAS memory for Claws-Mail/claws notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def claws_mail_claws_get_info() -> dict:
    """Return Claws-Mail/claws integration info for discovery/registry."""
    return {
        "name": "Claws-Mail/claws",
        "repo": "https://github.com/Claws-Mail/claws",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLAWS_MAIL_CLAWS_AVAILABLE,
        "load_error": _CLAWS_MAIL_CLAWS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_claws_mail_claws_available",
            "claws_mail_claws_memory_add",
            "claws_mail_claws_memory_search",
        ],
    }


__all__ = [
    "is_claws_mail_claws_available",
    "claws_mail_claws_memory_add",
    "claws_mail_claws_memory_search",
    "claws_mail_claws_get_info",
]

if _CLAWS_MAIL_CLAWS_AVAILABLE:
    _logger.info("Claws-Mail/claws adapter configured")
else:
    _logger.debug("Claws-Mail/claws adapter not configured")
