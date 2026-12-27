"""lincolnloop/python-qrcode integration for OKTIMAS.

lincolnloop/python-qrcode (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lincolnloop/python-qrcode

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LINCOLNLOOP_PYTHON_QRCODE_URL',)
_LINCOLNLOOP_PYTHON_QRCODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LINCOLNLOOP_PYTHON_QRCODE_ENDPOINT = _val
        break
_LINCOLNLOOP_PYTHON_QRCODE_AVAILABLE = bool(_LINCOLNLOOP_PYTHON_QRCODE_ENDPOINT)
_LINCOLNLOOP_PYTHON_QRCODE_IMPORT_ERROR = None if _LINCOLNLOOP_PYTHON_QRCODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the lincolnloop/python-qrcode adapter"
)


_logger = logging.getLogger("oktimas.lincolnloop_python_qrcode")


def is_lincolnloop_python_qrcode_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LINCOLNLOOP_PYTHON_QRCODE_AVAILABLE


def lincolnloop_python_qrcode_memory_add(text: str, namespace: str = "lincolnloop_python_qrcode") -> str:
    """Store a note in the OKTIMAS memory layer under the lincolnloop/python-qrcode namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lincolnloop_python_qrcode_memory_search(query: str, namespace: str = "lincolnloop_python_qrcode", k: int = 3) -> list:
    """Search OKTIMAS memory for lincolnloop/python-qrcode notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lincolnloop_python_qrcode_get_info() -> dict:
    """Return lincolnloop/python-qrcode integration info for discovery/registry."""
    return {
        "name": "lincolnloop/python-qrcode",
        "repo": "https://github.com/lincolnloop/python-qrcode",
        "license": "unverified",
        "kind": "adapter",
        "available": _LINCOLNLOOP_PYTHON_QRCODE_AVAILABLE,
        "load_error": _LINCOLNLOOP_PYTHON_QRCODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lincolnloop_python_qrcode_available",
            "lincolnloop_python_qrcode_memory_add",
            "lincolnloop_python_qrcode_memory_search",
        ],
    }


__all__ = [
    "is_lincolnloop_python_qrcode_available",
    "lincolnloop_python_qrcode_memory_add",
    "lincolnloop_python_qrcode_memory_search",
    "lincolnloop_python_qrcode_get_info",
]

if _LINCOLNLOOP_PYTHON_QRCODE_AVAILABLE:
    _logger.info("lincolnloop/python-qrcode adapter configured")
else:
    _logger.debug("lincolnloop/python-qrcode adapter not configured")
