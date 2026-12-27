"""ag-ui integration for OKTIMAS.

ag-ui (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ag-ui-protocol/ag-ui

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AG_UI_PROTOCOL_AG_UI_URL',)
_AG_UI_PROTOCOL_AG_UI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AG_UI_PROTOCOL_AG_UI_ENDPOINT = _val
        break
_AG_UI_PROTOCOL_AG_UI_AVAILABLE = bool(_AG_UI_PROTOCOL_AG_UI_ENDPOINT)
_AG_UI_PROTOCOL_AG_UI_IMPORT_ERROR = None if _AG_UI_PROTOCOL_AG_UI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ag-ui adapter"
)


_logger = logging.getLogger("oktimas.ag_ui_protocol_ag_ui")


def is_ag_ui_protocol_ag_ui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AG_UI_PROTOCOL_AG_UI_AVAILABLE


def ag_ui_protocol_ag_ui_memory_add(text: str, namespace: str = "ag_ui_protocol_ag_ui") -> str:
    """Store a note in the OKTIMAS memory layer under the ag-ui namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ag_ui_protocol_ag_ui_memory_search(query: str, namespace: str = "ag_ui_protocol_ag_ui", k: int = 3) -> list:
    """Search OKTIMAS memory for ag-ui notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ag_ui_protocol_ag_ui_get_info() -> dict:
    """Return ag-ui integration info for discovery/registry."""
    return {
        "name": "ag-ui",
        "repo": "https://github.com/ag-ui-protocol/ag-ui",
        "license": "MIT",
        "kind": "adapter",
        "available": _AG_UI_PROTOCOL_AG_UI_AVAILABLE,
        "load_error": _AG_UI_PROTOCOL_AG_UI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ag_ui_protocol_ag_ui_available",
            "ag_ui_protocol_ag_ui_memory_add",
            "ag_ui_protocol_ag_ui_memory_search",
        ],
    }


__all__ = [
    "is_ag_ui_protocol_ag_ui_available",
    "ag_ui_protocol_ag_ui_memory_add",
    "ag_ui_protocol_ag_ui_memory_search",
    "ag_ui_protocol_ag_ui_get_info",
]

if _AG_UI_PROTOCOL_AG_UI_AVAILABLE:
    _logger.info("ag-ui adapter configured")
else:
    _logger.debug("ag-ui adapter not configured")
