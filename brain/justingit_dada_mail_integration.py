"""justingit/dada-mail integration for OKTIMAS.

justingit/dada-mail (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/justingit/dada-mail

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JUSTINGIT_DADA_MAIL_URL',)
_JUSTINGIT_DADA_MAIL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JUSTINGIT_DADA_MAIL_ENDPOINT = _val
        break
_JUSTINGIT_DADA_MAIL_AVAILABLE = bool(_JUSTINGIT_DADA_MAIL_ENDPOINT)
_JUSTINGIT_DADA_MAIL_IMPORT_ERROR = None if _JUSTINGIT_DADA_MAIL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the justingit/dada-mail adapter"
)


_logger = logging.getLogger("oktimas.justingit_dada_mail")


def is_justingit_dada_mail_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JUSTINGIT_DADA_MAIL_AVAILABLE


def justingit_dada_mail_memory_add(text: str, namespace: str = "justingit_dada_mail") -> str:
    """Store a note in the OKTIMAS memory layer under the justingit/dada-mail namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def justingit_dada_mail_memory_search(query: str, namespace: str = "justingit_dada_mail", k: int = 3) -> list:
    """Search OKTIMAS memory for justingit/dada-mail notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def justingit_dada_mail_get_info() -> dict:
    """Return justingit/dada-mail integration info for discovery/registry."""
    return {
        "name": "justingit/dada-mail",
        "repo": "https://github.com/justingit/dada-mail",
        "license": "unverified",
        "kind": "adapter",
        "available": _JUSTINGIT_DADA_MAIL_AVAILABLE,
        "load_error": _JUSTINGIT_DADA_MAIL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_justingit_dada_mail_available",
            "justingit_dada_mail_memory_add",
            "justingit_dada_mail_memory_search",
        ],
    }


__all__ = [
    "is_justingit_dada_mail_available",
    "justingit_dada_mail_memory_add",
    "justingit_dada_mail_memory_search",
    "justingit_dada_mail_get_info",
]

if _JUSTINGIT_DADA_MAIL_AVAILABLE:
    _logger.info("justingit/dada-mail adapter configured")
else:
    _logger.debug("justingit/dada-mail adapter not configured")
