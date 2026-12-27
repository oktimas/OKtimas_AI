"""awesome-codex-skills integration for OKTIMAS.

awesome-codex-skills (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/composio-community/awesome-codex-skills

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AWESOME_CODEX_SKILLS_URL',)
_AWESOME_CODEX_SKILLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_CODEX_SKILLS_ENDPOINT = _val
        break
_AWESOME_CODEX_SKILLS_AVAILABLE = bool(_AWESOME_CODEX_SKILLS_ENDPOINT)
_AWESOME_CODEX_SKILLS_IMPORT_ERROR = None if _AWESOME_CODEX_SKILLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the awesome-codex-skills adapter"
)


_logger = logging.getLogger("oktimas.awesome_codex_skills")


def is_awesome_codex_skills_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_CODEX_SKILLS_AVAILABLE


def awesome_codex_skills_memory_add(text: str, namespace: str = "awesome_codex_skills") -> str:
    """Store a note in the OKTIMAS memory layer under the awesome-codex-skills namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_codex_skills_memory_search(query: str, namespace: str = "awesome_codex_skills", k: int = 3) -> list:
    """Search OKTIMAS memory for awesome-codex-skills notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_codex_skills_get_info() -> dict:
    """Return awesome-codex-skills integration info for discovery/registry."""
    return {
        "name": "awesome-codex-skills",
        "repo": "https://github.com/composio-community/awesome-codex-skills",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_CODEX_SKILLS_AVAILABLE,
        "load_error": _AWESOME_CODEX_SKILLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_codex_skills_available",
            "awesome_codex_skills_memory_add",
            "awesome_codex_skills_memory_search",
        ],
    }


__all__ = [
    "is_awesome_codex_skills_available",
    "awesome_codex_skills_memory_add",
    "awesome_codex_skills_memory_search",
    "awesome_codex_skills_get_info",
]

if _AWESOME_CODEX_SKILLS_AVAILABLE:
    _logger.info("awesome-codex-skills adapter configured")
else:
    _logger.debug("awesome-codex-skills adapter not configured")
