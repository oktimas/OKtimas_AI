"""awesome-design-md integration for OKTIMAS.

awesome-design-md (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/VoltAgent/awesome-design-md

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AWESOME_DESIGN_MD_URL',)
_AWESOME_DESIGN_MD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_DESIGN_MD_ENDPOINT = _val
        break
_AWESOME_DESIGN_MD_AVAILABLE = bool(_AWESOME_DESIGN_MD_ENDPOINT)
_AWESOME_DESIGN_MD_IMPORT_ERROR = None if _AWESOME_DESIGN_MD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the awesome-design-md adapter"
)


_logger = logging.getLogger("oktimas.awesome_design_md")


def is_awesome_design_md_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_DESIGN_MD_AVAILABLE


def awesome_design_md_memory_add(text: str, namespace: str = "awesome_design_md") -> str:
    """Store a note in the OKTIMAS memory layer under the awesome-design-md namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_design_md_memory_search(query: str, namespace: str = "awesome_design_md", k: int = 3) -> list:
    """Search OKTIMAS memory for awesome-design-md notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_design_md_get_info() -> dict:
    """Return awesome-design-md integration info for discovery/registry."""
    return {
        "name": "awesome-design-md",
        "repo": "https://github.com/VoltAgent/awesome-design-md",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_DESIGN_MD_AVAILABLE,
        "load_error": _AWESOME_DESIGN_MD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_design_md_available",
            "awesome_design_md_memory_add",
            "awesome_design_md_memory_search",
        ],
    }


__all__ = [
    "is_awesome_design_md_available",
    "awesome_design_md_memory_add",
    "awesome_design_md_memory_search",
    "awesome_design_md_get_info",
]

if _AWESOME_DESIGN_MD_AVAILABLE:
    _logger.info("awesome-design-md adapter configured")
else:
    _logger.debug("awesome-design-md adapter not configured")
