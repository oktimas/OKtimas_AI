"""hexojs/hexo integration for OKTIMAS.

hexojs/hexo (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hexojs/hexo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HEXOJS_HEXO_URL',)
_HEXOJS_HEXO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HEXOJS_HEXO_ENDPOINT = _val
        break
_HEXOJS_HEXO_AVAILABLE = bool(_HEXOJS_HEXO_ENDPOINT)
_HEXOJS_HEXO_IMPORT_ERROR = None if _HEXOJS_HEXO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the hexojs/hexo adapter"
)


_logger = logging.getLogger("oktimas.hexojs_hexo")


def is_hexojs_hexo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HEXOJS_HEXO_AVAILABLE


def hexojs_hexo_memory_add(text: str, namespace: str = "hexojs_hexo") -> str:
    """Store a note in the OKTIMAS memory layer under the hexojs/hexo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hexojs_hexo_memory_search(query: str, namespace: str = "hexojs_hexo", k: int = 3) -> list:
    """Search OKTIMAS memory for hexojs/hexo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hexojs_hexo_get_info() -> dict:
    """Return hexojs/hexo integration info for discovery/registry."""
    return {
        "name": "hexojs/hexo",
        "repo": "https://github.com/hexojs/hexo",
        "license": "unverified",
        "kind": "adapter",
        "available": _HEXOJS_HEXO_AVAILABLE,
        "load_error": _HEXOJS_HEXO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hexojs_hexo_available",
            "hexojs_hexo_memory_add",
            "hexojs_hexo_memory_search",
        ],
    }


__all__ = [
    "is_hexojs_hexo_available",
    "hexojs_hexo_memory_add",
    "hexojs_hexo_memory_search",
    "hexojs_hexo_get_info",
]

if _HEXOJS_HEXO_AVAILABLE:
    _logger.info("hexojs/hexo adapter configured")
else:
    _logger.debug("hexojs/hexo adapter not configured")
