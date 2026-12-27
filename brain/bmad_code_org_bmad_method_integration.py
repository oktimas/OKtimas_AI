"""BMAD-METHOD integration for OKTIMAS.

BMAD-METHOD (license NOASSERTION) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bmad-code-org/bmad-method

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BMAD_CODE_ORG_BMAD_METHOD_URL',)
_BMAD_CODE_ORG_BMAD_METHOD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BMAD_CODE_ORG_BMAD_METHOD_ENDPOINT = _val
        break
_BMAD_CODE_ORG_BMAD_METHOD_AVAILABLE = bool(_BMAD_CODE_ORG_BMAD_METHOD_ENDPOINT)
_BMAD_CODE_ORG_BMAD_METHOD_IMPORT_ERROR = None if _BMAD_CODE_ORG_BMAD_METHOD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BMAD-METHOD adapter"
)


_logger = logging.getLogger("oktimas.bmad_code_org_bmad_method")


def is_bmad_code_org_bmad_method_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BMAD_CODE_ORG_BMAD_METHOD_AVAILABLE


def bmad_code_org_bmad_method_memory_add(text: str, namespace: str = "bmad_code_org_bmad_method") -> str:
    """Store a note in the OKTIMAS memory layer under the BMAD-METHOD namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bmad_code_org_bmad_method_memory_search(query: str, namespace: str = "bmad_code_org_bmad_method", k: int = 3) -> list:
    """Search OKTIMAS memory for BMAD-METHOD notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bmad_code_org_bmad_method_get_info() -> dict:
    """Return BMAD-METHOD integration info for discovery/registry."""
    return {
        "name": "BMAD-METHOD",
        "repo": "https://github.com/bmad-code-org/bmad-method",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _BMAD_CODE_ORG_BMAD_METHOD_AVAILABLE,
        "load_error": _BMAD_CODE_ORG_BMAD_METHOD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bmad_code_org_bmad_method_available",
            "bmad_code_org_bmad_method_memory_add",
            "bmad_code_org_bmad_method_memory_search",
        ],
    }


__all__ = [
    "is_bmad_code_org_bmad_method_available",
    "bmad_code_org_bmad_method_memory_add",
    "bmad_code_org_bmad_method_memory_search",
    "bmad_code_org_bmad_method_get_info",
]

if _BMAD_CODE_ORG_BMAD_METHOD_AVAILABLE:
    _logger.info("BMAD-METHOD adapter configured")
else:
    _logger.debug("BMAD-METHOD adapter not configured")
