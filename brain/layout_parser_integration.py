"""LayoutParser integration for OKTIMAS.

LayoutParser (Apache-2.0) [661] — optional Python package bridge with OKTIMAS memory.
https://github.com/Layout-Parser/layout-parser

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LAYOUT_PARSER_AVAILABLE = False
_LAYOUT_PARSER_IMPORT_ERROR = None
try:
    import layoutparser  # type: ignore
    _LAYOUT_PARSER_AVAILABLE = True
    _LAYOUT_PARSER_IMPORT_ERROR = None
except BaseException as exc:
    _LAYOUT_PARSER_AVAILABLE = False
    _LAYOUT_PARSER_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.layout_parser")
_ENV_REQUIRED = ()


def is_layout_parser_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LAYOUT_PARSER_AVAILABLE


def layout_parser_memory_add(text: str, namespace: str = "layout_parser") -> str:
    """Store a note in the OKTIMAS memory layer under the LayoutParser namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def layout_parser_memory_search(query: str, namespace: str = "layout_parser", k: int = 3) -> list:
    """Search OKTIMAS memory for LayoutParser notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def layout_parser_get_info() -> dict:
    """Return LayoutParser integration info for discovery/registry."""
    info = {
        "name": "LayoutParser",
        "repo": "https://github.com/Layout-Parser/layout-parser",
        "license": "Apache-2.0",
        "package": "layoutparser",
        "available": _LAYOUT_PARSER_AVAILABLE,
        "load_error": _LAYOUT_PARSER_IMPORT_ERROR,
        "capabilities": [
            "is_layout_parser_available",
            "layout_parser_memory_add",
            "layout_parser_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_layout_parser_available",
    "layout_parser_memory_add",
    "layout_parser_memory_search",
    "layout_parser_get_info",
]

if _LAYOUT_PARSER_AVAILABLE:
    _logger.info("LayoutParser integration loaded")
else:
    _logger.debug("LayoutParser not available - no-op bridge")
