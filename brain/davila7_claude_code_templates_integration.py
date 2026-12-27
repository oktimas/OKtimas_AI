"""claude-code-templates integration for OKTIMAS.

claude-code-templates (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/davila7/claude-code-templates

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DAVILA7_CLAUDE_CODE_TEMPLATES_URL',)
_DAVILA7_CLAUDE_CODE_TEMPLATES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DAVILA7_CLAUDE_CODE_TEMPLATES_ENDPOINT = _val
        break
_DAVILA7_CLAUDE_CODE_TEMPLATES_AVAILABLE = bool(_DAVILA7_CLAUDE_CODE_TEMPLATES_ENDPOINT)
_DAVILA7_CLAUDE_CODE_TEMPLATES_IMPORT_ERROR = None if _DAVILA7_CLAUDE_CODE_TEMPLATES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the claude-code-templates adapter"
)


_logger = logging.getLogger("oktimas.davila7_claude_code_templates")


def is_davila7_claude_code_templates_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DAVILA7_CLAUDE_CODE_TEMPLATES_AVAILABLE


def davila7_claude_code_templates_memory_add(text: str, namespace: str = "davila7_claude_code_templates") -> str:
    """Store a note in the OKTIMAS memory layer under the claude-code-templates namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def davila7_claude_code_templates_memory_search(query: str, namespace: str = "davila7_claude_code_templates", k: int = 3) -> list:
    """Search OKTIMAS memory for claude-code-templates notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def davila7_claude_code_templates_get_info() -> dict:
    """Return claude-code-templates integration info for discovery/registry."""
    return {
        "name": "claude-code-templates",
        "repo": "https://github.com/davila7/claude-code-templates",
        "license": "MIT",
        "kind": "adapter",
        "available": _DAVILA7_CLAUDE_CODE_TEMPLATES_AVAILABLE,
        "load_error": _DAVILA7_CLAUDE_CODE_TEMPLATES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_davila7_claude_code_templates_available",
            "davila7_claude_code_templates_memory_add",
            "davila7_claude_code_templates_memory_search",
        ],
    }


__all__ = [
    "is_davila7_claude_code_templates_available",
    "davila7_claude_code_templates_memory_add",
    "davila7_claude_code_templates_memory_search",
    "davila7_claude_code_templates_get_info",
]

if _DAVILA7_CLAUDE_CODE_TEMPLATES_AVAILABLE:
    _logger.info("claude-code-templates adapter configured")
else:
    _logger.debug("claude-code-templates adapter not configured")
