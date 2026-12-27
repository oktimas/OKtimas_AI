"""wezterm integration for OKTIMAS.

wezterm (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wezterm/wezterm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WEZTERM_URL',)
_WEZTERM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WEZTERM_ENDPOINT = _val
        break
_WEZTERM_AVAILABLE = bool(_WEZTERM_ENDPOINT)
_WEZTERM_IMPORT_ERROR = None if _WEZTERM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the wezterm adapter"
)


_logger = logging.getLogger("oktimas.wezterm")


def is_wezterm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WEZTERM_AVAILABLE


def wezterm_memory_add(text: str, namespace: str = "wezterm") -> str:
    """Store a note in the OKTIMAS memory layer under the wezterm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wezterm_memory_search(query: str, namespace: str = "wezterm", k: int = 3) -> list:
    """Search OKTIMAS memory for wezterm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wezterm_get_info() -> dict:
    """Return wezterm integration info for discovery/registry."""
    return {
        "name": "wezterm",
        "repo": "https://github.com/wezterm/wezterm",
        "license": "unverified",
        "kind": "adapter",
        "available": _WEZTERM_AVAILABLE,
        "load_error": _WEZTERM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wezterm_available",
            "wezterm_memory_add",
            "wezterm_memory_search",
        ],
    }


__all__ = [
    "is_wezterm_available",
    "wezterm_memory_add",
    "wezterm_memory_search",
    "wezterm_get_info",
]

if _WEZTERM_AVAILABLE:
    _logger.info("wezterm adapter configured")
else:
    _logger.debug("wezterm adapter not configured")
