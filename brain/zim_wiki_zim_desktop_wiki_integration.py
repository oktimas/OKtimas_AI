"""zim-wiki/zim-desktop-wiki integration for OKTIMAS.

zim-wiki/zim-desktop-wiki (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zim-wiki/zim-desktop-wiki

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ZIM_WIKI_ZIM_DESKTOP_WIKI_URL',)
_ZIM_WIKI_ZIM_DESKTOP_WIKI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZIM_WIKI_ZIM_DESKTOP_WIKI_ENDPOINT = _val
        break
_ZIM_WIKI_ZIM_DESKTOP_WIKI_AVAILABLE = bool(_ZIM_WIKI_ZIM_DESKTOP_WIKI_ENDPOINT)
_ZIM_WIKI_ZIM_DESKTOP_WIKI_IMPORT_ERROR = None if _ZIM_WIKI_ZIM_DESKTOP_WIKI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the zim-wiki/zim-desktop-wiki adapter"
)


_logger = logging.getLogger("oktimas.zim_wiki_zim_desktop_wiki")


def is_zim_wiki_zim_desktop_wiki_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZIM_WIKI_ZIM_DESKTOP_WIKI_AVAILABLE


def zim_wiki_zim_desktop_wiki_memory_add(text: str, namespace: str = "zim_wiki_zim_desktop_wiki") -> str:
    """Store a note in the OKTIMAS memory layer under the zim-wiki/zim-desktop-wiki namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zim_wiki_zim_desktop_wiki_memory_search(query: str, namespace: str = "zim_wiki_zim_desktop_wiki", k: int = 3) -> list:
    """Search OKTIMAS memory for zim-wiki/zim-desktop-wiki notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zim_wiki_zim_desktop_wiki_get_info() -> dict:
    """Return zim-wiki/zim-desktop-wiki integration info for discovery/registry."""
    return {
        "name": "zim-wiki/zim-desktop-wiki",
        "repo": "https://github.com/zim-wiki/zim-desktop-wiki",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZIM_WIKI_ZIM_DESKTOP_WIKI_AVAILABLE,
        "load_error": _ZIM_WIKI_ZIM_DESKTOP_WIKI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zim_wiki_zim_desktop_wiki_available",
            "zim_wiki_zim_desktop_wiki_memory_add",
            "zim_wiki_zim_desktop_wiki_memory_search",
        ],
    }


__all__ = [
    "is_zim_wiki_zim_desktop_wiki_available",
    "zim_wiki_zim_desktop_wiki_memory_add",
    "zim_wiki_zim_desktop_wiki_memory_search",
    "zim_wiki_zim_desktop_wiki_get_info",
]

if _ZIM_WIKI_ZIM_DESKTOP_WIKI_AVAILABLE:
    _logger.info("zim-wiki/zim-desktop-wiki adapter configured")
else:
    _logger.debug("zim-wiki/zim-desktop-wiki adapter not configured")
