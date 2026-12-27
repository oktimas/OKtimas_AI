"""xdp-project/xdp-tutorial integration for OKTIMAS.

xdp-project/xdp-tutorial (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/xdp-project/xdp-tutorial

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('XDP_PROJECT_XDP_TUTORIAL_URL',)
_XDP_PROJECT_XDP_TUTORIAL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _XDP_PROJECT_XDP_TUTORIAL_ENDPOINT = _val
        break
_XDP_PROJECT_XDP_TUTORIAL_AVAILABLE = bool(_XDP_PROJECT_XDP_TUTORIAL_ENDPOINT)
_XDP_PROJECT_XDP_TUTORIAL_IMPORT_ERROR = None if _XDP_PROJECT_XDP_TUTORIAL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the xdp-project/xdp-tutorial adapter"
)


_logger = logging.getLogger("oktimas.xdp_project_xdp_tutorial")


def is_xdp_project_xdp_tutorial_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _XDP_PROJECT_XDP_TUTORIAL_AVAILABLE


def xdp_project_xdp_tutorial_memory_add(text: str, namespace: str = "xdp_project_xdp_tutorial") -> str:
    """Store a note in the OKTIMAS memory layer under the xdp-project/xdp-tutorial namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def xdp_project_xdp_tutorial_memory_search(query: str, namespace: str = "xdp_project_xdp_tutorial", k: int = 3) -> list:
    """Search OKTIMAS memory for xdp-project/xdp-tutorial notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def xdp_project_xdp_tutorial_get_info() -> dict:
    """Return xdp-project/xdp-tutorial integration info for discovery/registry."""
    return {
        "name": "xdp-project/xdp-tutorial",
        "repo": "https://github.com/xdp-project/xdp-tutorial",
        "license": "unverified",
        "kind": "adapter",
        "available": _XDP_PROJECT_XDP_TUTORIAL_AVAILABLE,
        "load_error": _XDP_PROJECT_XDP_TUTORIAL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_xdp_project_xdp_tutorial_available",
            "xdp_project_xdp_tutorial_memory_add",
            "xdp_project_xdp_tutorial_memory_search",
        ],
    }


__all__ = [
    "is_xdp_project_xdp_tutorial_available",
    "xdp_project_xdp_tutorial_memory_add",
    "xdp_project_xdp_tutorial_memory_search",
    "xdp_project_xdp_tutorial_get_info",
]

if _XDP_PROJECT_XDP_TUTORIAL_AVAILABLE:
    _logger.info("xdp-project/xdp-tutorial adapter configured")
else:
    _logger.debug("xdp-project/xdp-tutorial adapter not configured")
