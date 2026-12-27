"""kiwix/kiwix-tools integration for OKTIMAS.

kiwix/kiwix-tools (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kiwix/kiwix-tools

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KIWIX_KIWIX_TOOLS_URL',)
_KIWIX_KIWIX_TOOLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KIWIX_KIWIX_TOOLS_ENDPOINT = _val
        break
_KIWIX_KIWIX_TOOLS_AVAILABLE = bool(_KIWIX_KIWIX_TOOLS_ENDPOINT)
_KIWIX_KIWIX_TOOLS_IMPORT_ERROR = None if _KIWIX_KIWIX_TOOLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kiwix/kiwix-tools adapter"
)


_logger = logging.getLogger("oktimas.kiwix_kiwix_tools")


def is_kiwix_kiwix_tools_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KIWIX_KIWIX_TOOLS_AVAILABLE


def kiwix_kiwix_tools_memory_add(text: str, namespace: str = "kiwix_kiwix_tools") -> str:
    """Store a note in the OKTIMAS memory layer under the kiwix/kiwix-tools namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kiwix_kiwix_tools_memory_search(query: str, namespace: str = "kiwix_kiwix_tools", k: int = 3) -> list:
    """Search OKTIMAS memory for kiwix/kiwix-tools notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kiwix_kiwix_tools_get_info() -> dict:
    """Return kiwix/kiwix-tools integration info for discovery/registry."""
    return {
        "name": "kiwix/kiwix-tools",
        "repo": "https://github.com/kiwix/kiwix-tools",
        "license": "unverified",
        "kind": "adapter",
        "available": _KIWIX_KIWIX_TOOLS_AVAILABLE,
        "load_error": _KIWIX_KIWIX_TOOLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kiwix_kiwix_tools_available",
            "kiwix_kiwix_tools_memory_add",
            "kiwix_kiwix_tools_memory_search",
        ],
    }


__all__ = [
    "is_kiwix_kiwix_tools_available",
    "kiwix_kiwix_tools_memory_add",
    "kiwix_kiwix_tools_memory_search",
    "kiwix_kiwix_tools_get_info",
]

if _KIWIX_KIWIX_TOOLS_AVAILABLE:
    _logger.info("kiwix/kiwix-tools adapter configured")
else:
    _logger.debug("kiwix/kiwix-tools adapter not configured")
