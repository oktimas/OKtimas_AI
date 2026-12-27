"""KaTeX integration for OKTIMAS.

KaTeX (unverified) [1316] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/KaTeX/KaTeX

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_KATEX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KATEX_ENDPOINT = _val
        break
_KATEX_AVAILABLE = bool(_KATEX_ENDPOINT)
_KATEX_IMPORT_ERROR = None if _KATEX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the KaTeX adapter"
)


_logger = logging.getLogger("oktimas.katex")


def is_katex_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KATEX_AVAILABLE


def katex_memory_add(text: str, namespace: str = "katex") -> str:
    """Store a note in the OKTIMAS memory layer under the KaTeX namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def katex_memory_search(query: str, namespace: str = "katex", k: int = 3) -> list:
    """Search OKTIMAS memory for KaTeX notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def katex_get_info() -> dict:
    """Return KaTeX integration info for discovery/registry."""
    return {
        "name": "KaTeX",
        "repo": "https://github.com/KaTeX/KaTeX",
        "license": "unverified",
        "kind": "adapter",
        "available": _KATEX_AVAILABLE,
        "load_error": _KATEX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_katex_available",
            "katex_memory_add",
            "katex_memory_search",
        ],
    }


__all__ = [
    "is_katex_available",
    "katex_memory_add",
    "katex_memory_search",
    "katex_get_info",
]

if _KATEX_AVAILABLE:
    _logger.info("KaTeX adapter configured")
else:
    _logger.debug("KaTeX adapter not configured")
