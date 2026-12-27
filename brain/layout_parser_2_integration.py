"""layoutparser integration for OKTIMAS.

layoutparser (Apache-2.0) [1537] — optional Python package bridge with OKTIMAS memory.
https://github.com/Layout-Parser/layout-parser

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LAYOUT_PARSER_2_AVAILABLE = False
_LAYOUT_PARSER_2_IMPORT_ERROR = None
try:
    import layoutparser  # type: ignore
    _LAYOUT_PARSER_2_AVAILABLE = True
    _LAYOUT_PARSER_2_IMPORT_ERROR = None
except BaseException as exc:
    _LAYOUT_PARSER_2_AVAILABLE = False
    _LAYOUT_PARSER_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.layout_parser_2")
_ENV_REQUIRED = ()


def is_layout_parser_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LAYOUT_PARSER_2_AVAILABLE


def layout_parser_2_memory_add(text: str, namespace: str = "layout_parser_2") -> str:
    """Store a note in the OKTIMAS memory layer under the layoutparser namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def layout_parser_2_memory_search(query: str, namespace: str = "layout_parser_2", k: int = 3) -> list:
    """Search OKTIMAS memory for layoutparser notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def layout_parser_2_get_info() -> dict:
    """Return layoutparser integration info for discovery/registry."""
    info = {
        "name": "layoutparser",
        "repo": "https://github.com/Layout-Parser/layout-parser",
        "license": "Apache-2.0",
        "package": "layoutparser",
        "available": _LAYOUT_PARSER_2_AVAILABLE,
        "load_error": _LAYOUT_PARSER_2_IMPORT_ERROR,
        "capabilities": [
            "is_layout_parser_2_available",
            "layout_parser_2_memory_add",
            "layout_parser_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_layout_parser_2_available",
    "layout_parser_2_memory_add",
    "layout_parser_2_memory_search",
    "layout_parser_2_get_info",
]

if _LAYOUT_PARSER_2_AVAILABLE:
    _logger.info("layoutparser integration loaded")
else:
    _logger.debug("layoutparser not available - no-op bridge")
