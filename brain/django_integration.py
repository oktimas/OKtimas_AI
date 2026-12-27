"""Django integration for OKTIMAS.

Django (unverified) [508] — optional Python package bridge with OKTIMAS memory.
https://github.com/django/django

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DJANGO_AVAILABLE = False
_DJANGO_IMPORT_ERROR = None
try:
    import django  # type: ignore
    _DJANGO_AVAILABLE = True
    _DJANGO_IMPORT_ERROR = None
except BaseException as exc:
    _DJANGO_AVAILABLE = False
    _DJANGO_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.django")
_ENV_REQUIRED = ()


def is_django_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DJANGO_AVAILABLE


def django_memory_add(text: str, namespace: str = "django") -> str:
    """Store a note in the OKTIMAS memory layer under the Django namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def django_memory_search(query: str, namespace: str = "django", k: int = 3) -> list:
    """Search OKTIMAS memory for Django notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def django_get_info() -> dict:
    """Return Django integration info for discovery/registry."""
    info = {
        "name": "Django",
        "repo": "https://github.com/django/django",
        "license": "unverified",
        "package": "Django",
        "available": _DJANGO_AVAILABLE,
        "load_error": _DJANGO_IMPORT_ERROR,
        "capabilities": [
            "is_django_available",
            "django_memory_add",
            "django_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_django_available",
    "django_memory_add",
    "django_memory_search",
    "django_get_info",
]

if _DJANGO_AVAILABLE:
    _logger.info("Django integration loaded")
else:
    _logger.debug("Django not available - no-op bridge")
