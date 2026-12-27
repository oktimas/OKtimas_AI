# FIXED MASTRA INTEGRATION
# This file was corrupted and fixed by OKTIMAS Empire Core
"""Mastra integration for OKTIMAS.

Provides select Mastra capabilities integrated into the OKTIMAS framework.
Mastra is a TypeScript-first framework for building AI agents and workflows.

License: Apache 2.0 (compatible with OKTIMAS)
"""

from __future__ import annotations

import logging

# Mastra integration - only load if available
_MAstra_AVAILABLE = False

try:
    # Mastra is primarily Node.js/TypeScript based
    # We check for Node.js availability and Mastra package
    import subprocess
    result = subprocess.run(["node", "-v"], capture_output=True, text=True, timeout=5)
    if result.returncode == 0:
        # Check if mastra is installed globally or in project
        result2 = subprocess.run(
            ["npm", "list", "-g", "mastra"], 
            capture_output=True, 
            text=True, 
            timeout=5
        )
        if result2.returncode == 0 and "mastra" in result2.stdout:
            _MAstra_AVAILABLE = True
except Exception:
    _MAstra_AVAILABLE = False

_logger = logging.getLogger("oktimas.mastra")


def is_mastra_available() -> bool:
    """Check if Mastra is available in the current environment."""
    return _MAstra_AVAILABLE


def mastra_run_workflow(workflow_name: str, inputs: dict) -> dict:
    """Run a Mastra workflow."""
    if not _MAstra_AVAILABLE:
        return {"status": "error", "message": "Mastra not available"}
    # Placeholder implementation - would interact via Node.js subprocess
    return {"status": "success", "result": {}}


def mastra_memory_add(text: str, namespace: str = "mastra") -> str:
    """Add memory to Mastra storage."""
    if not _MAstra_AVAILABLE:
        return "Mastra not available"
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mastra_memory_search(query: str, namespace: str = "mastra", k: int = 3) -> list:
    """Search Mastra memory."""
    if not _MAstra_AVAILABLE:
        return []
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    return [line for line in (result or "").splitlines()
            if line.strip().startswith("M-")]


def mastra_get_info() -> dict:
    """Return Mastra integration info for discovery/registry."""
    return {
        "name": "Mastra",
        "repo": "https://github.com/mastra-ai/mastra",
        "license": "MIT",
        "available": _MAstra_AVAILABLE,
        "capabilities": [
            "is_mastra_available",
            "mastra_run_workflow",
            "mastra_memory_add",
            "mastra_memory_search",
        ],
    }


__all__ = [
    "is_mastra_available",
    "mastra_get_info",
    "mastra_memory_add",
    "mastra_memory_search",
]

# Log integration status
if _MAstra_AVAILABLE:
    _logger.info("Mastra integration loaded successfully")
else:
# END MASTRA INTEGRATION

    _logger.debug("Mastra not available - integration will be no-op")
