"""AI-Decision-Eval-Projects integration for OKTIMAS.

AI-Decision-Eval-Projects (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/danielrosehill/ai-decision-eval-projects

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AI_DECISION_EVAL_PROJECTS_URL',)
_AI_DECISION_EVAL_PROJECTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AI_DECISION_EVAL_PROJECTS_ENDPOINT = _val
        break
_AI_DECISION_EVAL_PROJECTS_AVAILABLE = bool(_AI_DECISION_EVAL_PROJECTS_ENDPOINT)
_AI_DECISION_EVAL_PROJECTS_IMPORT_ERROR = None if _AI_DECISION_EVAL_PROJECTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AI-Decision-Eval-Projects adapter"
)


_logger = logging.getLogger("oktimas.ai_decision_eval_projects")


def is_ai_decision_eval_projects_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AI_DECISION_EVAL_PROJECTS_AVAILABLE


def ai_decision_eval_projects_memory_add(text: str, namespace: str = "ai_decision_eval_projects") -> str:
    """Store a note in the OKTIMAS memory layer under the AI-Decision-Eval-Projects namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ai_decision_eval_projects_memory_search(query: str, namespace: str = "ai_decision_eval_projects", k: int = 3) -> list:
    """Search OKTIMAS memory for AI-Decision-Eval-Projects notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ai_decision_eval_projects_get_info() -> dict:
    """Return AI-Decision-Eval-Projects integration info for discovery/registry."""
    return {
        "name": "AI-Decision-Eval-Projects",
        "repo": "https://github.com/danielrosehill/ai-decision-eval-projects",
        "license": "unverified",
        "kind": "adapter",
        "available": _AI_DECISION_EVAL_PROJECTS_AVAILABLE,
        "load_error": _AI_DECISION_EVAL_PROJECTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ai_decision_eval_projects_available",
            "ai_decision_eval_projects_memory_add",
            "ai_decision_eval_projects_memory_search",
        ],
    }


__all__ = [
    "is_ai_decision_eval_projects_available",
    "ai_decision_eval_projects_memory_add",
    "ai_decision_eval_projects_memory_search",
    "ai_decision_eval_projects_get_info",
]

if _AI_DECISION_EVAL_PROJECTS_AVAILABLE:
    _logger.info("AI-Decision-Eval-Projects adapter configured")
else:
    _logger.debug("AI-Decision-Eval-Projects adapter not configured")
