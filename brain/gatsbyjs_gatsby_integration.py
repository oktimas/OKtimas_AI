"""gatsbyjs/gatsby integration for OKTIMAS.

gatsbyjs/gatsby (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gatsbyjs/gatsby

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GATSBYJS_GATSBY_URL',)
_GATSBYJS_GATSBY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GATSBYJS_GATSBY_ENDPOINT = _val
        break
_GATSBYJS_GATSBY_AVAILABLE = bool(_GATSBYJS_GATSBY_ENDPOINT)
_GATSBYJS_GATSBY_IMPORT_ERROR = None if _GATSBYJS_GATSBY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gatsbyjs/gatsby adapter"
)


_logger = logging.getLogger("oktimas.gatsbyjs_gatsby")


def is_gatsbyjs_gatsby_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GATSBYJS_GATSBY_AVAILABLE


def gatsbyjs_gatsby_memory_add(text: str, namespace: str = "gatsbyjs_gatsby") -> str:
    """Store a note in the OKTIMAS memory layer under the gatsbyjs/gatsby namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gatsbyjs_gatsby_memory_search(query: str, namespace: str = "gatsbyjs_gatsby", k: int = 3) -> list:
    """Search OKTIMAS memory for gatsbyjs/gatsby notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gatsbyjs_gatsby_get_info() -> dict:
    """Return gatsbyjs/gatsby integration info for discovery/registry."""
    return {
        "name": "gatsbyjs/gatsby",
        "repo": "https://github.com/gatsbyjs/gatsby",
        "license": "unverified",
        "kind": "adapter",
        "available": _GATSBYJS_GATSBY_AVAILABLE,
        "load_error": _GATSBYJS_GATSBY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gatsbyjs_gatsby_available",
            "gatsbyjs_gatsby_memory_add",
            "gatsbyjs_gatsby_memory_search",
        ],
    }


__all__ = [
    "is_gatsbyjs_gatsby_available",
    "gatsbyjs_gatsby_memory_add",
    "gatsbyjs_gatsby_memory_search",
    "gatsbyjs_gatsby_get_info",
]

if _GATSBYJS_GATSBY_AVAILABLE:
    _logger.info("gatsbyjs/gatsby adapter configured")
else:
    _logger.debug("gatsbyjs/gatsby adapter not configured")
