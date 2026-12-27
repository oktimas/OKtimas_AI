"""Flask integration for OKTIMAS.

Flask (unverified) [509] — optional Python package bridge with OKTIMAS memory.
https://github.com/pallets/flask

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FLASK_AVAILABLE = False
_FLASK_IMPORT_ERROR = None
try:
    import flask  # type: ignore
    _FLASK_AVAILABLE = True
    _FLASK_IMPORT_ERROR = None
except BaseException as exc:
    _FLASK_AVAILABLE = False
    _FLASK_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.flask")
_ENV_REQUIRED = ()


def is_flask_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FLASK_AVAILABLE


def flask_memory_add(text: str, namespace: str = "flask") -> str:
    """Store a note in the OKTIMAS memory layer under the Flask namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def flask_memory_search(query: str, namespace: str = "flask", k: int = 3) -> list:
    """Search OKTIMAS memory for Flask notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def flask_get_info() -> dict:
    """Return Flask integration info for discovery/registry."""
    info = {
        "name": "Flask",
        "repo": "https://github.com/pallets/flask",
        "license": "unverified",
        "package": "Flask",
        "available": _FLASK_AVAILABLE,
        "load_error": _FLASK_IMPORT_ERROR,
        "capabilities": [
            "is_flask_available",
            "flask_memory_add",
            "flask_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_flask_available",
    "flask_memory_add",
    "flask_memory_search",
    "flask_get_info",
]

if _FLASK_AVAILABLE:
    _logger.info("Flask integration loaded")
else:
    _logger.debug("Flask not available - no-op bridge")
