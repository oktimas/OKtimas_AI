"""inukshuk/anystyle-parser integration for OKTIMAS.

inukshuk/anystyle-parser (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/inukshuk/anystyle-parser

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('INUKSHUK_ANYSTYLE_PARSER_URL',)
_INUKSHUK_ANYSTYLE_PARSER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INUKSHUK_ANYSTYLE_PARSER_ENDPOINT = _val
        break
_INUKSHUK_ANYSTYLE_PARSER_AVAILABLE = bool(_INUKSHUK_ANYSTYLE_PARSER_ENDPOINT)
_INUKSHUK_ANYSTYLE_PARSER_IMPORT_ERROR = None if _INUKSHUK_ANYSTYLE_PARSER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the inukshuk/anystyle-parser adapter"
)


_logger = logging.getLogger("oktimas.inukshuk_anystyle_parser")


def is_inukshuk_anystyle_parser_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INUKSHUK_ANYSTYLE_PARSER_AVAILABLE


def inukshuk_anystyle_parser_memory_add(text: str, namespace: str = "inukshuk_anystyle_parser") -> str:
    """Store a note in the OKTIMAS memory layer under the inukshuk/anystyle-parser namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def inukshuk_anystyle_parser_memory_search(query: str, namespace: str = "inukshuk_anystyle_parser", k: int = 3) -> list:
    """Search OKTIMAS memory for inukshuk/anystyle-parser notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def inukshuk_anystyle_parser_get_info() -> dict:
    """Return inukshuk/anystyle-parser integration info for discovery/registry."""
    return {
        "name": "inukshuk/anystyle-parser",
        "repo": "https://github.com/inukshuk/anystyle-parser",
        "license": "unverified",
        "kind": "adapter",
        "available": _INUKSHUK_ANYSTYLE_PARSER_AVAILABLE,
        "load_error": _INUKSHUK_ANYSTYLE_PARSER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_inukshuk_anystyle_parser_available",
            "inukshuk_anystyle_parser_memory_add",
            "inukshuk_anystyle_parser_memory_search",
        ],
    }


__all__ = [
    "is_inukshuk_anystyle_parser_available",
    "inukshuk_anystyle_parser_memory_add",
    "inukshuk_anystyle_parser_memory_search",
    "inukshuk_anystyle_parser_get_info",
]

if _INUKSHUK_ANYSTYLE_PARSER_AVAILABLE:
    _logger.info("inukshuk/anystyle-parser adapter configured")
else:
    _logger.debug("inukshuk/anystyle-parser adapter not configured")
