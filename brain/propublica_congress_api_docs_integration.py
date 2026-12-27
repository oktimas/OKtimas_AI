"""propublica/congress-api-docs integration for OKTIMAS.

propublica/congress-api-docs (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/propublica/congress-api-docs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PROPUBLICA_CONGRESS_API_DOCS_URL',)
_PROPUBLICA_CONGRESS_API_DOCS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PROPUBLICA_CONGRESS_API_DOCS_ENDPOINT = _val
        break
_PROPUBLICA_CONGRESS_API_DOCS_AVAILABLE = bool(_PROPUBLICA_CONGRESS_API_DOCS_ENDPOINT)
_PROPUBLICA_CONGRESS_API_DOCS_IMPORT_ERROR = None if _PROPUBLICA_CONGRESS_API_DOCS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the propublica/congress-api-docs adapter"
)


_logger = logging.getLogger("oktimas.propublica_congress_api_docs")


def is_propublica_congress_api_docs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PROPUBLICA_CONGRESS_API_DOCS_AVAILABLE


def propublica_congress_api_docs_memory_add(text: str, namespace: str = "propublica_congress_api_docs") -> str:
    """Store a note in the OKTIMAS memory layer under the propublica/congress-api-docs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def propublica_congress_api_docs_memory_search(query: str, namespace: str = "propublica_congress_api_docs", k: int = 3) -> list:
    """Search OKTIMAS memory for propublica/congress-api-docs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def propublica_congress_api_docs_get_info() -> dict:
    """Return propublica/congress-api-docs integration info for discovery/registry."""
    return {
        "name": "propublica/congress-api-docs",
        "repo": "https://github.com/propublica/congress-api-docs",
        "license": "unverified",
        "kind": "adapter",
        "available": _PROPUBLICA_CONGRESS_API_DOCS_AVAILABLE,
        "load_error": _PROPUBLICA_CONGRESS_API_DOCS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_propublica_congress_api_docs_available",
            "propublica_congress_api_docs_memory_add",
            "propublica_congress_api_docs_memory_search",
        ],
    }


__all__ = [
    "is_propublica_congress_api_docs_available",
    "propublica_congress_api_docs_memory_add",
    "propublica_congress_api_docs_memory_search",
    "propublica_congress_api_docs_get_info",
]

if _PROPUBLICA_CONGRESS_API_DOCS_AVAILABLE:
    _logger.info("propublica/congress-api-docs adapter configured")
else:
    _logger.debug("propublica/congress-api-docs adapter not configured")
