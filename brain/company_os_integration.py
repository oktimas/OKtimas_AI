"""company-os integration for OKTIMAS.

company-os (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kortix-ai/CompanyOS

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COMPANY_OS_URL',)
_COMPANY_OS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COMPANY_OS_ENDPOINT = _val
        break
_COMPANY_OS_AVAILABLE = bool(_COMPANY_OS_ENDPOINT)
_COMPANY_OS_IMPORT_ERROR = None if _COMPANY_OS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the company-os adapter"
)


_logger = logging.getLogger("oktimas.company_os")


def is_company_os_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COMPANY_OS_AVAILABLE


def company_os_memory_add(text: str, namespace: str = "company_os") -> str:
    """Store a note in the OKTIMAS memory layer under the company-os namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def company_os_memory_search(query: str, namespace: str = "company_os", k: int = 3) -> list:
    """Search OKTIMAS memory for company-os notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def company_os_get_info() -> dict:
    """Return company-os integration info for discovery/registry."""
    return {
        "name": "company-os",
        "repo": "https://github.com/kortix-ai/CompanyOS",
        "license": "unverified",
        "kind": "adapter",
        "available": _COMPANY_OS_AVAILABLE,
        "load_error": _COMPANY_OS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_company_os_available",
            "company_os_memory_add",
            "company_os_memory_search",
        ],
    }


__all__ = [
    "is_company_os_available",
    "company_os_memory_add",
    "company_os_memory_search",
    "company_os_get_info",
]

if _COMPANY_OS_AVAILABLE:
    _logger.info("company-os adapter configured")
else:
    _logger.debug("company-os adapter not configured")
