"""huashu-design integration for OKTIMAS.

huashu-design (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alchaincyf/huashu-design

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HUASHU_DESIGN_URL',)
_HUASHU_DESIGN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HUASHU_DESIGN_ENDPOINT = _val
        break
_HUASHU_DESIGN_AVAILABLE = bool(_HUASHU_DESIGN_ENDPOINT)
_HUASHU_DESIGN_IMPORT_ERROR = None if _HUASHU_DESIGN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the huashu-design adapter"
)


_logger = logging.getLogger("oktimas.huashu_design")


def is_huashu_design_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HUASHU_DESIGN_AVAILABLE


def huashu_design_memory_add(text: str, namespace: str = "huashu_design") -> str:
    """Store a note in the OKTIMAS memory layer under the huashu-design namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def huashu_design_memory_search(query: str, namespace: str = "huashu_design", k: int = 3) -> list:
    """Search OKTIMAS memory for huashu-design notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def huashu_design_get_info() -> dict:
    """Return huashu-design integration info for discovery/registry."""
    return {
        "name": "huashu-design",
        "repo": "https://github.com/alchaincyf/huashu-design",
        "license": "unverified",
        "kind": "adapter",
        "available": _HUASHU_DESIGN_AVAILABLE,
        "load_error": _HUASHU_DESIGN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_huashu_design_available",
            "huashu_design_memory_add",
            "huashu_design_memory_search",
        ],
    }


__all__ = [
    "is_huashu_design_available",
    "huashu_design_memory_add",
    "huashu_design_memory_search",
    "huashu_design_get_info",
]

if _HUASHU_DESIGN_AVAILABLE:
    _logger.info("huashu-design adapter configured")
else:
    _logger.debug("huashu-design adapter not configured")
