"""react-email-editor integration for OKTIMAS.

react-email-editor (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/unlayer/react-email-editor

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REACT_EMAIL_EDITOR_URL',)
_REACT_EMAIL_EDITOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REACT_EMAIL_EDITOR_ENDPOINT = _val
        break
_REACT_EMAIL_EDITOR_AVAILABLE = bool(_REACT_EMAIL_EDITOR_ENDPOINT)
_REACT_EMAIL_EDITOR_IMPORT_ERROR = None if _REACT_EMAIL_EDITOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the react-email-editor adapter"
)


_logger = logging.getLogger("oktimas.react_email_editor")


def is_react_email_editor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REACT_EMAIL_EDITOR_AVAILABLE


def react_email_editor_memory_add(text: str, namespace: str = "react_email_editor") -> str:
    """Store a note in the OKTIMAS memory layer under the react-email-editor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def react_email_editor_memory_search(query: str, namespace: str = "react_email_editor", k: int = 3) -> list:
    """Search OKTIMAS memory for react-email-editor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def react_email_editor_get_info() -> dict:
    """Return react-email-editor integration info for discovery/registry."""
    return {
        "name": "react-email-editor",
        "repo": "https://github.com/unlayer/react-email-editor",
        "license": "unverified",
        "kind": "adapter",
        "available": _REACT_EMAIL_EDITOR_AVAILABLE,
        "load_error": _REACT_EMAIL_EDITOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_react_email_editor_available",
            "react_email_editor_memory_add",
            "react_email_editor_memory_search",
        ],
    }


__all__ = [
    "is_react_email_editor_available",
    "react_email_editor_memory_add",
    "react_email_editor_memory_search",
    "react_email_editor_get_info",
]

if _REACT_EMAIL_EDITOR_AVAILABLE:
    _logger.info("react-email-editor adapter configured")
else:
    _logger.debug("react-email-editor adapter not configured")
