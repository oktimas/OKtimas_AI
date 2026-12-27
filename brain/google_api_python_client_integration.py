"""Google API Python Client integration for OKTIMAS.

Provides select google-api-python-client capabilities integrated into the OKTIMAS
framework. This is the official Google client library used to talk to Google
Workspace APIs (Drive, Gmail, Calendar, Sheets, Docs, YouTube Data, ...).

License: Apache 2.0 (compatible with OKTIMAS)
Original: https://github.com/googleapis/google-api-python-client
"""

from __future__ import annotations

import logging

# Google API Python Client - only usable if installed
_GOOGLE_API_PYTHON_CLIENT_AVAILABLE = False

try:
    from googleapiclient.discovery import build as _google_build  # noqa: F401
    _GOOGLE_API_PYTHON_CLIENT_AVAILABLE = True
except Exception:
    _GOOGLE_API_PYTHON_CLIENT_AVAILABLE = False

_logger = logging.getLogger("oktimas.google_api_python_client")

# Services this client can reach (kept small and honest).
_SERVICES = [
    "drive", "gmail", "calendar", "sheets", "docs", "youtube", "tasks", "people",
]


def is_google_api_python_client_available() -> bool:
    """Check if google-api-python-client is importable."""
    return _GOOGLE_API_PYTHON_CLIENT_AVAILABLE


def google_api_python_client_get_info() -> dict:
    """Return Google API Python Client integration info."""
    return {
        "name": "Google API Python Client",
        "url": "https://github.com/googleapis/google-api-python-client",
        "license": "Apache-2.0",
        "available": _GOOGLE_API_PYTHON_CLIENT_AVAILABLE,
        "services": list(_SERVICES),
        "functions": [
            "is_google_api_python_client_available",
            "google_api_python_client_get_info",
            "google_api_python_client_build",
            "google_api_python_client_memory_add",
            "google_api_python_client_memory_search",
        ],
    }


def google_api_python_client_build(service: str = "drive", version: str = "v3",
                                   credentials=None):
    """Build a Google API service client.

    Returns the service object, or None when the library/credentials are missing.
    Credentials must be supplied by the caller (never read from source).
    """
    if not _GOOGLE_API_PYTHON_CLIENT_AVAILABLE or credentials is None:
        return None
    if service not in _SERVICES:
        _logger.warning("unsupported service requested: %s", service)
        return None
    try:
        return _google_build(service, version, credentials=credentials)
    except Exception as e:  # network/auth failures must not crash OKTIMAS
        _logger.error("build(%s, %s) failed: %s", service, version, e)
        return None


def google_api_python_client_memory_add(text: str,
                                        namespace: str = "google_api_python_client") -> str:
    """Store a Google-API-related note in the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def google_api_python_client_memory_search(
    query: str, namespace: str = "google_api_python_client", k: int = 3
) -> list:
    """Search Google-API-related notes via the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_google_api_python_client_available",
    "google_api_python_client_get_info",
    "google_api_python_client_build",
    "google_api_python_client_memory_add",
    "google_api_python_client_memory_search",
]

if _GOOGLE_API_PYTHON_CLIENT_AVAILABLE:
    _logger.info("Google API Python Client integration loaded successfully")
else:
    _logger.debug("google-api-python-client not installed - integration is no-op")