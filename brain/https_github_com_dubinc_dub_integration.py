"""https://github.com/dubinc/dub integration for OKTIMAS.

https://github.com/dubinc/dub (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dubinc/dub

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HTTPS_GITHUB_COM_DUBINC_DUB_URL',)
_HTTPS_GITHUB_COM_DUBINC_DUB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HTTPS_GITHUB_COM_DUBINC_DUB_ENDPOINT = _val
        break
_HTTPS_GITHUB_COM_DUBINC_DUB_AVAILABLE = bool(_HTTPS_GITHUB_COM_DUBINC_DUB_ENDPOINT)
_HTTPS_GITHUB_COM_DUBINC_DUB_IMPORT_ERROR = None if _HTTPS_GITHUB_COM_DUBINC_DUB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the https://github.com/dubinc/dub adapter"
)


_logger = logging.getLogger("oktimas.https_github_com_dubinc_dub")


def is_https_github_com_dubinc_dub_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HTTPS_GITHUB_COM_DUBINC_DUB_AVAILABLE


def https_github_com_dubinc_dub_memory_add(text: str, namespace: str = "https_github_com_dubinc_dub") -> str:
    """Store a note in the OKTIMAS memory layer under the https://github.com/dubinc/dub namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def https_github_com_dubinc_dub_memory_search(query: str, namespace: str = "https_github_com_dubinc_dub", k: int = 3) -> list:
    """Search OKTIMAS memory for https://github.com/dubinc/dub notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def https_github_com_dubinc_dub_get_info() -> dict:
    """Return https://github.com/dubinc/dub integration info for discovery/registry."""
    return {
        "name": "https://github.com/dubinc/dub",
        "repo": "https://github.com/dubinc/dub",
        "license": "unverified",
        "kind": "adapter",
        "available": _HTTPS_GITHUB_COM_DUBINC_DUB_AVAILABLE,
        "load_error": _HTTPS_GITHUB_COM_DUBINC_DUB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_https_github_com_dubinc_dub_available",
            "https_github_com_dubinc_dub_memory_add",
            "https_github_com_dubinc_dub_memory_search",
        ],
    }


__all__ = [
    "is_https_github_com_dubinc_dub_available",
    "https_github_com_dubinc_dub_memory_add",
    "https_github_com_dubinc_dub_memory_search",
    "https_github_com_dubinc_dub_get_info",
]

if _HTTPS_GITHUB_COM_DUBINC_DUB_AVAILABLE:
    _logger.info("https://github.com/dubinc/dub adapter configured")
else:
    _logger.debug("https://github.com/dubinc/dub adapter not configured")
