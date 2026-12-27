"""Awesome-GUI-Agent integration for OKTIMAS.

Awesome-GUI-Agent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/showlab/Awesome-GUI-Agent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AWESOME_GUI_AGENT_URL',)
_AWESOME_GUI_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_GUI_AGENT_ENDPOINT = _val
        break
_AWESOME_GUI_AGENT_AVAILABLE = bool(_AWESOME_GUI_AGENT_ENDPOINT)
_AWESOME_GUI_AGENT_IMPORT_ERROR = None if _AWESOME_GUI_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Awesome-GUI-Agent adapter"
)


_logger = logging.getLogger("oktimas.awesome_gui_agent")


def is_awesome_gui_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_GUI_AGENT_AVAILABLE


def awesome_gui_agent_memory_add(text: str, namespace: str = "awesome_gui_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the Awesome-GUI-Agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_gui_agent_memory_search(query: str, namespace: str = "awesome_gui_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for Awesome-GUI-Agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_gui_agent_get_info() -> dict:
    """Return Awesome-GUI-Agent integration info for discovery/registry."""
    return {
        "name": "Awesome-GUI-Agent",
        "repo": "https://github.com/showlab/Awesome-GUI-Agent",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_GUI_AGENT_AVAILABLE,
        "load_error": _AWESOME_GUI_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_gui_agent_available",
            "awesome_gui_agent_memory_add",
            "awesome_gui_agent_memory_search",
        ],
    }


__all__ = [
    "is_awesome_gui_agent_available",
    "awesome_gui_agent_memory_add",
    "awesome_gui_agent_memory_search",
    "awesome_gui_agent_get_info",
]

if _AWESOME_GUI_AGENT_AVAILABLE:
    _logger.info("Awesome-GUI-Agent adapter configured")
else:
    _logger.debug("Awesome-GUI-Agent adapter not configured")
