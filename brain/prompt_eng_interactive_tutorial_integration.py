"""prompt-eng-interactive-tutorial integration for OKTIMAS.

prompt-eng-interactive-tutorial (unverified) [1361] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/anthropics/prompt-eng-interactive-tutorial

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_PROMPT_ENG_INTERACTIVE_TUTORIAL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PROMPT_ENG_INTERACTIVE_TUTORIAL_ENDPOINT = _val
        break
_PROMPT_ENG_INTERACTIVE_TUTORIAL_AVAILABLE = bool(_PROMPT_ENG_INTERACTIVE_TUTORIAL_ENDPOINT)
_PROMPT_ENG_INTERACTIVE_TUTORIAL_IMPORT_ERROR = None if _PROMPT_ENG_INTERACTIVE_TUTORIAL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the prompt-eng-interactive-tutorial adapter"
)


_logger = logging.getLogger("oktimas.prompt_eng_interactive_tutorial")


def is_prompt_eng_interactive_tutorial_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PROMPT_ENG_INTERACTIVE_TUTORIAL_AVAILABLE


def prompt_eng_interactive_tutorial_memory_add(text: str, namespace: str = "prompt_eng_interactive_tutorial") -> str:
    """Store a note in the OKTIMAS memory layer under the prompt-eng-interactive-tutorial namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def prompt_eng_interactive_tutorial_memory_search(query: str, namespace: str = "prompt_eng_interactive_tutorial", k: int = 3) -> list:
    """Search OKTIMAS memory for prompt-eng-interactive-tutorial notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def prompt_eng_interactive_tutorial_get_info() -> dict:
    """Return prompt-eng-interactive-tutorial integration info for discovery/registry."""
    return {
        "name": "prompt-eng-interactive-tutorial",
        "repo": "https://github.com/anthropics/prompt-eng-interactive-tutorial",
        "license": "unverified",
        "kind": "adapter",
        "available": _PROMPT_ENG_INTERACTIVE_TUTORIAL_AVAILABLE,
        "load_error": _PROMPT_ENG_INTERACTIVE_TUTORIAL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_prompt_eng_interactive_tutorial_available",
            "prompt_eng_interactive_tutorial_memory_add",
            "prompt_eng_interactive_tutorial_memory_search",
        ],
    }


__all__ = [
    "is_prompt_eng_interactive_tutorial_available",
    "prompt_eng_interactive_tutorial_memory_add",
    "prompt_eng_interactive_tutorial_memory_search",
    "prompt_eng_interactive_tutorial_get_info",
]

if _PROMPT_ENG_INTERACTIVE_TUTORIAL_AVAILABLE:
    _logger.info("prompt-eng-interactive-tutorial adapter configured")
else:
    _logger.debug("prompt-eng-interactive-tutorial adapter not configured")
