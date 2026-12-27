"""ComplianceAsCode integration for OKTIMAS.

SCAP security guide content (data only).
https://github.com/ComplianceAsCode/content

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COMPLIANCE_SSG_PATH',)
_COMPLIANCEASCODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COMPLIANCEASCODE_ENDPOINT = _val
        break
_COMPLIANCEASCODE_AVAILABLE = bool(_COMPLIANCEASCODE_ENDPOINT)
_COMPLIANCEASCODE_IMPORT_ERROR = None if _COMPLIANCEASCODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ComplianceAsCode adapter"
)


_logger = logging.getLogger("oktimas.complianceascode")


def is_complianceascode_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COMPLIANCEASCODE_AVAILABLE


def complianceascode_memory_add(text: str, namespace: str = "complianceascode") -> str:
    """Store a note in the OKTIMAS memory layer under the ComplianceAsCode namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def complianceascode_memory_search(query: str, namespace: str = "complianceascode", k: int = 3) -> list:
    """Search OKTIMAS memory for ComplianceAsCode notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def complianceascode_get_info() -> dict:
    """Return ComplianceAsCode integration info for discovery/registry."""
    return {
        "name": "ComplianceAsCode",
        "repo": "https://github.com/ComplianceAsCode/content",
        "license": "unverified",
        "kind": "adapter",
        "available": _COMPLIANCEASCODE_AVAILABLE,
        "load_error": _COMPLIANCEASCODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_complianceascode_available",
            "complianceascode_memory_add",
            "complianceascode_memory_search",
        ],
    }


__all__ = [
    "is_complianceascode_available",
    "complianceascode_memory_add",
    "complianceascode_memory_search",
    "complianceascode_get_info",
]

if _COMPLIANCEASCODE_AVAILABLE:
    _logger.info("ComplianceAsCode adapter configured")
else:
    _logger.debug("ComplianceAsCode adapter not configured")
