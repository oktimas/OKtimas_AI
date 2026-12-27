"""anki integration for OKTIMAS.

anki (unverified) [1357] — optional Python package bridge with OKTIMAS memory.
https://github.com/ankitects/anki

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ANKI_2_AVAILABLE = False
_ANKI_2_IMPORT_ERROR = None
try:
    import anki  # type: ignore
    _ANKI_2_AVAILABLE = True
    _ANKI_2_IMPORT_ERROR = None
except BaseException as exc:
    _ANKI_2_AVAILABLE = False
    _ANKI_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.anki_2")
_ENV_REQUIRED = ()


def is_anki_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ANKI_2_AVAILABLE


def anki_2_memory_add(text: str, namespace: str = "anki_2") -> str:
    """Store a note in the OKTIMAS memory layer under the anki namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def anki_2_memory_search(query: str, namespace: str = "anki_2", k: int = 3) -> list:
    """Search OKTIMAS memory for anki notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def anki_2_get_info() -> dict:
    """Return anki integration info for discovery/registry."""
    info = {
        "name": "anki",
        "repo": "https://github.com/ankitects/anki",
        "license": "unverified",
        "package": "anki",
        "available": _ANKI_2_AVAILABLE,
        "load_error": _ANKI_2_IMPORT_ERROR,
        "capabilities": [
            "is_anki_2_available",
            "anki_2_memory_add",
            "anki_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_anki_2_available",
    "anki_2_memory_add",
    "anki_2_memory_search",
    "anki_2_get_info",
]

if _ANKI_2_AVAILABLE:
    _logger.info("anki integration loaded")
else:
    _logger.debug("anki not available - no-op bridge")
