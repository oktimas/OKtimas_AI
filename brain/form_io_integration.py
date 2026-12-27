"""Form.io integration for OKTIMAS.

Form.io (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/formio/formio

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FORM_IO_URL',)
_FORM_IO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FORM_IO_ENDPOINT = _val
        break
_FORM_IO_AVAILABLE = bool(_FORM_IO_ENDPOINT)
_FORM_IO_IMPORT_ERROR = None if _FORM_IO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Form.io adapter"
)


_logger = logging.getLogger("oktimas.form_io")


def is_form_io_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FORM_IO_AVAILABLE


def form_io_memory_add(text: str, namespace: str = "form_io") -> str:
    """Store a note in the OKTIMAS memory layer under the Form.io namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def form_io_memory_search(query: str, namespace: str = "form_io", k: int = 3) -> list:
    """Search OKTIMAS memory for Form.io notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def form_io_get_info() -> dict:
    """Return Form.io integration info for discovery/registry."""
    return {
        "name": "Form.io",
        "repo": "https://github.com/formio/formio",
        "license": "unverified",
        "kind": "adapter",
        "available": _FORM_IO_AVAILABLE,
        "load_error": _FORM_IO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_form_io_available",
            "form_io_memory_add",
            "form_io_memory_search",
        ],
    }


__all__ = [
    "is_form_io_available",
    "form_io_memory_add",
    "form_io_memory_search",
    "form_io_get_info",
]

if _FORM_IO_AVAILABLE:
    _logger.info("Form.io adapter configured")
else:
    _logger.debug("Form.io adapter not configured")
