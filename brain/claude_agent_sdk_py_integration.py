"""Claude Agent SDK Python integration for OKTIMAS.

Claude Agent SDK Python (MIT) [B108] — optional Python package bridge with OKTIMAS memory.
https://github.com/anthropics/claude-agent-sdk-python

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CLAUDE_AGENT_SDK_PY_AVAILABLE = False
_CLAUDE_AGENT_SDK_PY_IMPORT_ERROR = None
try:
    import claude_agent_sdk  # type: ignore
    _CLAUDE_AGENT_SDK_PY_AVAILABLE = True
    _CLAUDE_AGENT_SDK_PY_IMPORT_ERROR = None
except Exception as exc:
    _CLAUDE_AGENT_SDK_PY_AVAILABLE = False
    _CLAUDE_AGENT_SDK_PY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.claude_agent_sdk_py")
_ENV_REQUIRED = ('ANTHROPIC_API_KEY',)


def is_claude_agent_sdk_py_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CLAUDE_AGENT_SDK_PY_AVAILABLE


def claude_agent_sdk_py_memory_add(text: str, namespace: str = "claude_agent_sdk_py") -> str:
    """Store a note in the OKTIMAS memory layer under the Claude Agent SDK Python namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def claude_agent_sdk_py_memory_search(query: str, namespace: str = "claude_agent_sdk_py", k: int = 3) -> list:
    """Search OKTIMAS memory for Claude Agent SDK Python notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def claude_agent_sdk_py_get_info() -> dict:
    """Return Claude Agent SDK Python integration info for discovery/registry."""
    info = {
        "name": "Claude Agent SDK Python",
        "repo": "https://github.com/anthropics/claude-agent-sdk-python",
        "license": "MIT",
        "package": "claude-agent-sdk",
        "available": _CLAUDE_AGENT_SDK_PY_AVAILABLE,
        "load_error": _CLAUDE_AGENT_SDK_PY_IMPORT_ERROR,
        "capabilities": [
            "is_claude_agent_sdk_py_available",
            "claude_agent_sdk_py_memory_add",
            "claude_agent_sdk_py_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_claude_agent_sdk_py_available",
    "claude_agent_sdk_py_memory_add",
    "claude_agent_sdk_py_memory_search",
    "claude_agent_sdk_py_get_info",
]

if _CLAUDE_AGENT_SDK_PY_AVAILABLE:
    _logger.info("Claude Agent SDK Python integration loaded")
else:
    _logger.debug("Claude Agent SDK Python not available - no-op bridge")
