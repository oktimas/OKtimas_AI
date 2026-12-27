"""jblindsay/whitebox-tools integration for OKTIMAS.

jblindsay/whitebox-tools (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jblindsay/whitebox-tools

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JBLINDSAY_WHITEBOX_TOOLS_URL',)
_JBLINDSAY_WHITEBOX_TOOLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JBLINDSAY_WHITEBOX_TOOLS_ENDPOINT = _val
        break
_JBLINDSAY_WHITEBOX_TOOLS_AVAILABLE = bool(_JBLINDSAY_WHITEBOX_TOOLS_ENDPOINT)
_JBLINDSAY_WHITEBOX_TOOLS_IMPORT_ERROR = None if _JBLINDSAY_WHITEBOX_TOOLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the jblindsay/whitebox-tools adapter"
)


_logger = logging.getLogger("oktimas.jblindsay_whitebox_tools")


def is_jblindsay_whitebox_tools_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JBLINDSAY_WHITEBOX_TOOLS_AVAILABLE


def jblindsay_whitebox_tools_memory_add(text: str, namespace: str = "jblindsay_whitebox_tools") -> str:
    """Store a note in the OKTIMAS memory layer under the jblindsay/whitebox-tools namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jblindsay_whitebox_tools_memory_search(query: str, namespace: str = "jblindsay_whitebox_tools", k: int = 3) -> list:
    """Search OKTIMAS memory for jblindsay/whitebox-tools notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jblindsay_whitebox_tools_get_info() -> dict:
    """Return jblindsay/whitebox-tools integration info for discovery/registry."""
    return {
        "name": "jblindsay/whitebox-tools",
        "repo": "https://github.com/jblindsay/whitebox-tools",
        "license": "unverified",
        "kind": "adapter",
        "available": _JBLINDSAY_WHITEBOX_TOOLS_AVAILABLE,
        "load_error": _JBLINDSAY_WHITEBOX_TOOLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jblindsay_whitebox_tools_available",
            "jblindsay_whitebox_tools_memory_add",
            "jblindsay_whitebox_tools_memory_search",
        ],
    }


__all__ = [
    "is_jblindsay_whitebox_tools_available",
    "jblindsay_whitebox_tools_memory_add",
    "jblindsay_whitebox_tools_memory_search",
    "jblindsay_whitebox_tools_get_info",
]

if _JBLINDSAY_WHITEBOX_TOOLS_AVAILABLE:
    _logger.info("jblindsay/whitebox-tools adapter configured")
else:
    _logger.debug("jblindsay/whitebox-tools adapter not configured")
