"""sre-interview-prep-guide integration for OKTIMAS.

sre-interview-prep-guide (unverified) [1393] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mxssl/sre-interview-prep-guide

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SRE_INTERVIEW_PREP_GUIDE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SRE_INTERVIEW_PREP_GUIDE_ENDPOINT = _val
        break
_SRE_INTERVIEW_PREP_GUIDE_AVAILABLE = bool(_SRE_INTERVIEW_PREP_GUIDE_ENDPOINT)
_SRE_INTERVIEW_PREP_GUIDE_IMPORT_ERROR = None if _SRE_INTERVIEW_PREP_GUIDE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the sre-interview-prep-guide adapter"
)


_logger = logging.getLogger("oktimas.sre_interview_prep_guide")


def is_sre_interview_prep_guide_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SRE_INTERVIEW_PREP_GUIDE_AVAILABLE


def sre_interview_prep_guide_memory_add(text: str, namespace: str = "sre_interview_prep_guide") -> str:
    """Store a note in the OKTIMAS memory layer under the sre-interview-prep-guide namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sre_interview_prep_guide_memory_search(query: str, namespace: str = "sre_interview_prep_guide", k: int = 3) -> list:
    """Search OKTIMAS memory for sre-interview-prep-guide notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sre_interview_prep_guide_get_info() -> dict:
    """Return sre-interview-prep-guide integration info for discovery/registry."""
    return {
        "name": "sre-interview-prep-guide",
        "repo": "https://github.com/mxssl/sre-interview-prep-guide",
        "license": "unverified",
        "kind": "adapter",
        "available": _SRE_INTERVIEW_PREP_GUIDE_AVAILABLE,
        "load_error": _SRE_INTERVIEW_PREP_GUIDE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sre_interview_prep_guide_available",
            "sre_interview_prep_guide_memory_add",
            "sre_interview_prep_guide_memory_search",
        ],
    }


__all__ = [
    "is_sre_interview_prep_guide_available",
    "sre_interview_prep_guide_memory_add",
    "sre_interview_prep_guide_memory_search",
    "sre_interview_prep_guide_get_info",
]

if _SRE_INTERVIEW_PREP_GUIDE_AVAILABLE:
    _logger.info("sre-interview-prep-guide adapter configured")
else:
    _logger.debug("sre-interview-prep-guide adapter not configured")
