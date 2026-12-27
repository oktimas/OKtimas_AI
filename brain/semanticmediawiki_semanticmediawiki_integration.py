"""SemanticMediaWiki/SemanticMediaWiki integration for OKTIMAS.

SemanticMediaWiki/SemanticMediaWiki (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/SemanticMediaWiki/SemanticMediaWiki

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SEMANTICMEDIAWIKI_SEMANTICMEDIAWIKI_URL',)
_SEMANTICMEDIAWIKI_SEMANTICMEDIAWIKI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SEMANTICMEDIAWIKI_SEMANTICMEDIAWIKI_ENDPOINT = _val
        break
_SEMANTICMEDIAWIKI_SEMANTICMEDIAWIKI_AVAILABLE = bool(_SEMANTICMEDIAWIKI_SEMANTICMEDIAWIKI_ENDPOINT)
_SEMANTICMEDIAWIKI_SEMANTICMEDIAWIKI_IMPORT_ERROR = None if _SEMANTICMEDIAWIKI_SEMANTICMEDIAWIKI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SemanticMediaWiki/SemanticMediaWiki adapter"
)


_logger = logging.getLogger("oktimas.semanticmediawiki_semanticmediawiki")


def is_semanticmediawiki_semanticmediawiki_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SEMANTICMEDIAWIKI_SEMANTICMEDIAWIKI_AVAILABLE


def semanticmediawiki_semanticmediawiki_memory_add(text: str, namespace: str = "semanticmediawiki_semanticmediawiki") -> str:
    """Store a note in the OKTIMAS memory layer under the SemanticMediaWiki/SemanticMediaWiki namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def semanticmediawiki_semanticmediawiki_memory_search(query: str, namespace: str = "semanticmediawiki_semanticmediawiki", k: int = 3) -> list:
    """Search OKTIMAS memory for SemanticMediaWiki/SemanticMediaWiki notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def semanticmediawiki_semanticmediawiki_get_info() -> dict:
    """Return SemanticMediaWiki/SemanticMediaWiki integration info for discovery/registry."""
    return {
        "name": "SemanticMediaWiki/SemanticMediaWiki",
        "repo": "https://github.com/SemanticMediaWiki/SemanticMediaWiki",
        "license": "unverified",
        "kind": "adapter",
        "available": _SEMANTICMEDIAWIKI_SEMANTICMEDIAWIKI_AVAILABLE,
        "load_error": _SEMANTICMEDIAWIKI_SEMANTICMEDIAWIKI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_semanticmediawiki_semanticmediawiki_available",
            "semanticmediawiki_semanticmediawiki_memory_add",
            "semanticmediawiki_semanticmediawiki_memory_search",
        ],
    }


__all__ = [
    "is_semanticmediawiki_semanticmediawiki_available",
    "semanticmediawiki_semanticmediawiki_memory_add",
    "semanticmediawiki_semanticmediawiki_memory_search",
    "semanticmediawiki_semanticmediawiki_get_info",
]

if _SEMANTICMEDIAWIKI_SEMANTICMEDIAWIKI_AVAILABLE:
    _logger.info("SemanticMediaWiki/SemanticMediaWiki adapter configured")
else:
    _logger.debug("SemanticMediaWiki/SemanticMediaWiki adapter not configured")
