"""owasp-llm-top10 integration for OKTIMAS.

owasp-llm-top10 (unverified) [1494] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OWASP/www-project-top-10-for-large-language-model-applications

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_WWW_PROJECT_TOP_10_FOR_LARGE_LANGUAGE_MODEL_APPLICATIONS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WWW_PROJECT_TOP_10_FOR_LARGE_LANGUAGE_MODEL_APPLICATIONS_ENDPOINT = _val
        break
_WWW_PROJECT_TOP_10_FOR_LARGE_LANGUAGE_MODEL_APPLICATIONS_AVAILABLE = bool(_WWW_PROJECT_TOP_10_FOR_LARGE_LANGUAGE_MODEL_APPLICATIONS_ENDPOINT)
_WWW_PROJECT_TOP_10_FOR_LARGE_LANGUAGE_MODEL_APPLICATIONS_IMPORT_ERROR = None if _WWW_PROJECT_TOP_10_FOR_LARGE_LANGUAGE_MODEL_APPLICATIONS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the owasp-llm-top10 adapter"
)


_logger = logging.getLogger("oktimas.www_project_top_10_for_large_language_model_applications")


def is_www_project_top_10_for_large_language_model_applications_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WWW_PROJECT_TOP_10_FOR_LARGE_LANGUAGE_MODEL_APPLICATIONS_AVAILABLE


def www_project_top_10_for_large_language_model_applications_memory_add(text: str, namespace: str = "www_project_top_10_for_large_language_model_applications") -> str:
    """Store a note in the OKTIMAS memory layer under the owasp-llm-top10 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def www_project_top_10_for_large_language_model_applications_memory_search(query: str, namespace: str = "www_project_top_10_for_large_language_model_applications", k: int = 3) -> list:
    """Search OKTIMAS memory for owasp-llm-top10 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def www_project_top_10_for_large_language_model_applications_get_info() -> dict:
    """Return owasp-llm-top10 integration info for discovery/registry."""
    return {
        "name": "owasp-llm-top10",
        "repo": "https://github.com/OWASP/www-project-top-10-for-large-language-model-applications",
        "license": "unverified",
        "kind": "adapter",
        "available": _WWW_PROJECT_TOP_10_FOR_LARGE_LANGUAGE_MODEL_APPLICATIONS_AVAILABLE,
        "load_error": _WWW_PROJECT_TOP_10_FOR_LARGE_LANGUAGE_MODEL_APPLICATIONS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_www_project_top_10_for_large_language_model_applications_available",
            "www_project_top_10_for_large_language_model_applications_memory_add",
            "www_project_top_10_for_large_language_model_applications_memory_search",
        ],
    }


__all__ = [
    "is_www_project_top_10_for_large_language_model_applications_available",
    "www_project_top_10_for_large_language_model_applications_memory_add",
    "www_project_top_10_for_large_language_model_applications_memory_search",
    "www_project_top_10_for_large_language_model_applications_get_info",
]

if _WWW_PROJECT_TOP_10_FOR_LARGE_LANGUAGE_MODEL_APPLICATIONS_AVAILABLE:
    _logger.info("owasp-llm-top10 adapter configured")
else:
    _logger.debug("owasp-llm-top10 adapter not configured")
