"""Jobs_Applier_AI_Agent integration for OKTIMAS.

Jobs_Applier_AI_Agent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/feder-cr/Jobs_Applier_AI_Agent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JOBS_APPLIER_AI_AGENT_URL',)
_JOBS_APPLIER_AI_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JOBS_APPLIER_AI_AGENT_ENDPOINT = _val
        break
_JOBS_APPLIER_AI_AGENT_AVAILABLE = bool(_JOBS_APPLIER_AI_AGENT_ENDPOINT)
_JOBS_APPLIER_AI_AGENT_IMPORT_ERROR = None if _JOBS_APPLIER_AI_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Jobs_Applier_AI_Agent adapter"
)


_logger = logging.getLogger("oktimas.jobs_applier_ai_agent")


def is_jobs_applier_ai_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JOBS_APPLIER_AI_AGENT_AVAILABLE


def jobs_applier_ai_agent_memory_add(text: str, namespace: str = "jobs_applier_ai_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the Jobs_Applier_AI_Agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jobs_applier_ai_agent_memory_search(query: str, namespace: str = "jobs_applier_ai_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for Jobs_Applier_AI_Agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jobs_applier_ai_agent_get_info() -> dict:
    """Return Jobs_Applier_AI_Agent integration info for discovery/registry."""
    return {
        "name": "Jobs_Applier_AI_Agent",
        "repo": "https://github.com/feder-cr/Jobs_Applier_AI_Agent",
        "license": "unverified",
        "kind": "adapter",
        "available": _JOBS_APPLIER_AI_AGENT_AVAILABLE,
        "load_error": _JOBS_APPLIER_AI_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jobs_applier_ai_agent_available",
            "jobs_applier_ai_agent_memory_add",
            "jobs_applier_ai_agent_memory_search",
        ],
    }


__all__ = [
    "is_jobs_applier_ai_agent_available",
    "jobs_applier_ai_agent_memory_add",
    "jobs_applier_ai_agent_memory_search",
    "jobs_applier_ai_agent_get_info",
]

if _JOBS_APPLIER_AI_AGENT_AVAILABLE:
    _logger.info("Jobs_Applier_AI_Agent adapter configured")
else:
    _logger.debug("Jobs_Applier_AI_Agent adapter not configured")
