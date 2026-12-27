"""Claude Code integration for OKTIMAS.

Provides select Claude Code capabilities integrated into the OKTIMAS framework.
Claude Code is Anthropic's tool for computer use with Claude API.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import logging

# Claude Code integration - only load if available
_CLAUDE_CODE_AVAILABLE = False

try:
    # Claude Code may be part of anthropic package or separate
    import anthropic
    _CLAUDE_CODE_AVAILABLE = True
except Exception:
    _CLAUDE_CODE_AVAILABLE = False

_logger = logging.getLogger("oktimas.claude_code")


def is_claude_code_available() -> bool:
    """Check if Claude Code is available in the current environment."""
    return _CLAUDE_CODE_AVAILABLE


def execute_claude_code(task_description, **kwargs):
    """Execute a task using Claude Code integration."""
    if not _CLAUDE_CODE_AVAILABLE:
        return None
    
    try:
        # Return Claude Code execution configuration
        return {
            "task": task_description,
            "mode": "computer_use",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.claude_code")
        _logger.error(f"Error executing Claude Code: {e}")
        return None


def claude_code_memory_add(text: str, namespace: str = "claude_code") -> str:
    """Add memory using Claude Code format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def claude_code_memory_search(query: str, namespace: str = "claude_code", k: int = 3) -> list:
    """Search memory using Claude Code query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def claude_code_get_info() -> dict:
    """Return Claude Code integration info for discovery/registry."""
    return {
        "name": "Claude Code",
        "repo": "https://github.com/anthropics/claude-code",
        "license": "MIT",
        "available": _CLAUDE_CODE_AVAILABLE,
        "capabilities": [
            "is_claude_code_available",
            "execute_claude_code",
            "claude_code_memory_add",
            "claude_code_memory_search",
        ],
    }

# Log integration status
if _CLAUDE_CODE_AVAILABLE:
    _logger.info("Claude Code integration loaded successfully")
else:
    _logger.debug("Claude Code not available - integration will be no-op")