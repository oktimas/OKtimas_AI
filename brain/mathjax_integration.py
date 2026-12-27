"""MathJax integration for OKTIMAS.

MathJax (unverified) [1317] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mathjax/MathJax

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MATHJAX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MATHJAX_ENDPOINT = _val
        break
_MATHJAX_AVAILABLE = bool(_MATHJAX_ENDPOINT)
_MATHJAX_IMPORT_ERROR = None if _MATHJAX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MathJax adapter"
)


_logger = logging.getLogger("oktimas.mathjax")


def is_mathjax_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MATHJAX_AVAILABLE


def mathjax_memory_add(text: str, namespace: str = "mathjax") -> str:
    """Store a note in the OKTIMAS memory layer under the MathJax namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mathjax_memory_search(query: str, namespace: str = "mathjax", k: int = 3) -> list:
    """Search OKTIMAS memory for MathJax notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mathjax_get_info() -> dict:
    """Return MathJax integration info for discovery/registry."""
    return {
        "name": "MathJax",
        "repo": "https://github.com/mathjax/MathJax",
        "license": "unverified",
        "kind": "adapter",
        "available": _MATHJAX_AVAILABLE,
        "load_error": _MATHJAX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mathjax_available",
            "mathjax_memory_add",
            "mathjax_memory_search",
        ],
    }


__all__ = [
    "is_mathjax_available",
    "mathjax_memory_add",
    "mathjax_memory_search",
    "mathjax_get_info",
]

if _MATHJAX_AVAILABLE:
    _logger.info("MathJax adapter configured")
else:
    _logger.debug("MathJax adapter not configured")
