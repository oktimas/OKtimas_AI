"""design.md integration for OKTIMAS.

design.md (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/google-labs-code/design.md

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DESIGN_MD_URL',)
_DESIGN_MD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DESIGN_MD_ENDPOINT = _val
        break
_DESIGN_MD_AVAILABLE = bool(_DESIGN_MD_ENDPOINT)
_DESIGN_MD_IMPORT_ERROR = None if _DESIGN_MD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the design.md adapter"
)


_logger = logging.getLogger("oktimas.design_md")


def is_design_md_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DESIGN_MD_AVAILABLE


def design_md_memory_add(text: str, namespace: str = "design_md") -> str:
    """Store a note in the OKTIMAS memory layer under the design.md namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def design_md_memory_search(query: str, namespace: str = "design_md", k: int = 3) -> list:
    """Search OKTIMAS memory for design.md notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def design_md_get_info() -> dict:
    """Return design.md integration info for discovery/registry."""
    return {
        "name": "design.md",
        "repo": "https://github.com/google-labs-code/design.md",
        "license": "unverified",
        "kind": "adapter",
        "available": _DESIGN_MD_AVAILABLE,
        "load_error": _DESIGN_MD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_design_md_available",
            "design_md_memory_add",
            "design_md_memory_search",
        ],
    }


__all__ = [
    "is_design_md_available",
    "design_md_memory_add",
    "design_md_memory_search",
    "design_md_get_info",
]

if _DESIGN_MD_AVAILABLE:
    _logger.info("design.md adapter configured")
else:
    _logger.debug("design.md adapter not configured")
