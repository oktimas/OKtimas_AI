"""Open Parse integration for OKTIMAS.

Open Parse (MIT) [116] — optional Python package bridge with OKTIMAS memory.
https://github.com/Filimoa/open-parse

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OPEN_PARSE_AVAILABLE = False
_OPEN_PARSE_IMPORT_ERROR = None
try:
    import openparse  # type: ignore
    _OPEN_PARSE_AVAILABLE = True
    _OPEN_PARSE_IMPORT_ERROR = None
except BaseException as exc:
    _OPEN_PARSE_AVAILABLE = False
    _OPEN_PARSE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.open_parse")
_ENV_REQUIRED = ('OPEN_PARSE_URL',)


def is_open_parse_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OPEN_PARSE_AVAILABLE


def open_parse_memory_add(text: str, namespace: str = "open_parse") -> str:
    """Store a note in the OKTIMAS memory layer under the Open Parse namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_parse_memory_search(query: str, namespace: str = "open_parse", k: int = 3) -> list:
    """Search OKTIMAS memory for Open Parse notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_parse_get_info() -> dict:
    """Return Open Parse integration info for discovery/registry."""
    info = {
        "name": "Open Parse",
        "repo": "https://github.com/Filimoa/open-parse",
        "license": "MIT",
        "package": "openparse",
        "available": _OPEN_PARSE_AVAILABLE,
        "load_error": _OPEN_PARSE_IMPORT_ERROR,
        "capabilities": [
            "is_open_parse_available",
            "open_parse_memory_add",
            "open_parse_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_open_parse_available",
    "open_parse_memory_add",
    "open_parse_memory_search",
    "open_parse_get_info",
]

if _OPEN_PARSE_AVAILABLE:
    _logger.info("Open Parse integration loaded")
else:
    _logger.debug("Open Parse not available - no-op bridge")
