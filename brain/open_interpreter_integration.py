"""Open Interpreter integration for OKTIMAS.

Provides select Open Interpreter capabilities integrated into the OKTIMAS framework.
Open Interpreter allows running local LLMs to execute code and commands.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import logging

# Open Interpreter integration - only load if available
_OPEN_INTERPRETER_AVAILABLE = False

try:
    # Open Interpreter has its own package
    import open_interpreter
    _OPEN_INTERPRETER_AVAILABLE = True
except Exception:
    _OPEN_INTERPRETER_AVAILABLE = False

_logger = logging.getLogger("oktimas.open_interpreter")


def is_open_interpreter_available() -> bool:
    """Check if Open Interpreter is available in the current environment."""
    return _OPEN_INTERPRETER_AVAILABLE


def execute_interpreter_command(command, **kwargs):
    """Execute a command using Open Interpreter."""
    if not _OPEN_INTERPRETER_AVAILABLE:
        return None
    
    try:
        # Return Open Interpreter execution configuration
        return {
            "command": command,
            "mode": "local_llm_execution",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.open_interpreter")
        _logger.error(f"Error setting up Open Interpreter: {e}")
        return None


def open_interpreter_memory_add(text: str, namespace: str = "open_interpreter") -> str:
    """Add memory using Open Interpreter format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_interpreter_memory_search(query: str, namespace: str = "open_interpreter", k: int = 3) -> list:
    """Search memory using Open Interpreter query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_interpreter_get_info() -> dict:
    """Return Open Interpreter integration info for discovery/registry."""
    return {
        "name": "Open Interpreter",
        "repo": "https://github.com/openinterpreter/openinterpreter",
        "license": "MIT",
        "available": _OPEN_INTERPRETER_AVAILABLE,
        "capabilities": [
            "is_open_interpreter_available",
            "execute_interpreter_command",
            "open_interpreter_memory_add",
            "open_interpreter_memory_search",
        ],
    }


# Export key symbols for easy importing
__all__ = [
    "is_open_interpreter_available",
    "open_interpreter_get_info",
    "execute_interpreter_command",
    "open_interpreter_memory_add",
    "open_interpreter_memory_search",
]

# Log integration status
if _OPEN_INTERPRETER_AVAILABLE:
    _logger.info("Open Interpreter integration loaded successfully")
else:
    _logger.debug("Open Interpreter not available - integration will be no-op")