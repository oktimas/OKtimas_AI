"""scispaCy integration for OKTIMAS.

Biomedical NLP models for spaCy.
https://github.com/allenai/scispacy

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SCISPACY_AVAILABLE = False
_SCISPACY_IMPORT_ERROR = None
try:
    import scispacy  # type: ignore
    _SCISPACY_AVAILABLE = True
    _SCISPACY_IMPORT_ERROR = None
except Exception as exc:
    _SCISPACY_AVAILABLE = False
    _SCISPACY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.scispacy")
_ENV_REQUIRED = ()


def is_scispacy_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SCISPACY_AVAILABLE


def scispacy_memory_add(text: str, namespace: str = "scispacy") -> str:
    """Store a note in the OKTIMAS memory layer under the scispaCy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def scispacy_memory_search(query: str, namespace: str = "scispacy", k: int = 3) -> list:
    """Search OKTIMAS memory for scispaCy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def scispacy_get_info() -> dict:
    """Return scispaCy integration info for discovery/registry."""
    info = {
        "name": "scispaCy",
        "repo": "https://github.com/allenai/scispacy",
        "license": "Apache-2.0",
        "package": "scispacy",
        "available": _SCISPACY_AVAILABLE,
        "load_error": _SCISPACY_IMPORT_ERROR,
        "capabilities": [
            "is_scispacy_available",
            "scispacy_memory_add",
            "scispacy_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_scispacy_available",
    "scispacy_memory_add",
    "scispacy_memory_search",
    "scispacy_get_info",
]

if _SCISPACY_AVAILABLE:
    _logger.info("scispaCy integration loaded")
else:
    _logger.debug("scispaCy not available - no-op bridge")
