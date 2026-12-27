"""alphagov/govuk-frontend integration for OKTIMAS.

alphagov/govuk-frontend (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alphagov/govuk-frontend

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ALPHAGOV_GOVUK_FRONTEND_URL',)
_ALPHAGOV_GOVUK_FRONTEND_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ALPHAGOV_GOVUK_FRONTEND_ENDPOINT = _val
        break
_ALPHAGOV_GOVUK_FRONTEND_AVAILABLE = bool(_ALPHAGOV_GOVUK_FRONTEND_ENDPOINT)
_ALPHAGOV_GOVUK_FRONTEND_IMPORT_ERROR = None if _ALPHAGOV_GOVUK_FRONTEND_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the alphagov/govuk-frontend adapter"
)


_logger = logging.getLogger("oktimas.alphagov_govuk_frontend")


def is_alphagov_govuk_frontend_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ALPHAGOV_GOVUK_FRONTEND_AVAILABLE


def alphagov_govuk_frontend_memory_add(text: str, namespace: str = "alphagov_govuk_frontend") -> str:
    """Store a note in the OKTIMAS memory layer under the alphagov/govuk-frontend namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def alphagov_govuk_frontend_memory_search(query: str, namespace: str = "alphagov_govuk_frontend", k: int = 3) -> list:
    """Search OKTIMAS memory for alphagov/govuk-frontend notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def alphagov_govuk_frontend_get_info() -> dict:
    """Return alphagov/govuk-frontend integration info for discovery/registry."""
    return {
        "name": "alphagov/govuk-frontend",
        "repo": "https://github.com/alphagov/govuk-frontend",
        "license": "unverified",
        "kind": "adapter",
        "available": _ALPHAGOV_GOVUK_FRONTEND_AVAILABLE,
        "load_error": _ALPHAGOV_GOVUK_FRONTEND_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_alphagov_govuk_frontend_available",
            "alphagov_govuk_frontend_memory_add",
            "alphagov_govuk_frontend_memory_search",
        ],
    }


__all__ = [
    "is_alphagov_govuk_frontend_available",
    "alphagov_govuk_frontend_memory_add",
    "alphagov_govuk_frontend_memory_search",
    "alphagov_govuk_frontend_get_info",
]

if _ALPHAGOV_GOVUK_FRONTEND_AVAILABLE:
    _logger.info("alphagov/govuk-frontend adapter configured")
else:
    _logger.debug("alphagov/govuk-frontend adapter not configured")
