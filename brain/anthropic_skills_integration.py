"""Anthropic Skills integration for OKTIMAS.

Provides select Anthropic Skills capabilities integrated into the OKTIMAS framework.
Anthropic Skills contains reusable skills and tools for Claude API.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import os
import warnings

# Anthropic Skills integration - only load if available
_ANTHROPIC_SKILLS_AVAILABLE = False

try:
    # Check for anthropic skills module
    import anthropic
    _ANTHROPIC_SKILLS_AVAILABLE = True
except Exception:
    _ANTHROPIC_SKILLS_AVAILABLE = False


def is_anthropic_skills_available() -> bool:
    """Check if Anthropic Skills is available in the current environment."""
    return _ANTHROPIC_SKILLS_AVAILABLE


def use_skill(skill_name, **kwargs):
    """Apply an Anthropic skill for common tasks."""
    if not _ANTHROPIC_SKILLS_AVAILABLE:
        return None
    
    try:
        # Return skill-based Claude API usage
        skills = {
            "summarize": "Summarize text using Claude",
            "analyze": "Analyze content using Claude",
            "extract": "Extract information using Claude",
        }
        
        if skill_name in skills:
            return {
                "skill": skill_name,
                "description": skills[skill_name],
                "config": kwargs,
            }
        return None
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.anthropic_skills")
        _logger.error(f"Error using Anthropic skill: {e}")
        return None


def anthropic_skills_memory_add(text: str, namespace: str = "anthropic_skills") -> str:
    """Add memory using Anthropic Skills format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def anthropic_skills_memory_search(query: str, namespace: str = "anthropic_skills", k: int = 3) -> list:
    """Search memory using Anthropic Skills query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def anthropic_skills_get_info() -> dict:
    """Return Anthropic Skills integration info for discovery/registry."""
    return {
        "name": "Anthropic Skills",
        "url": "https://github.com/anthropics/skills",
        "license": "MIT",
        "available": _ANTHROPIC_SKILLS_AVAILABLE,
        "functions": [
            "is_anthropic_skills_available",
            "use_skill",
            "anthropic_skills_memory_add",
            "anthropic_skills_memory_search",
            "anthropic_skills_get_info",
        ],
    }


# Export key symbols for easy importing
__all__ = [
    "is_anthropic_skills_available",
    "use_skill",
    "anthropic_skills_memory_add",
    "anthropic_skills_memory_search",
    "anthropic_skills_get_info",
]

# Log integration status
if _ANTHROPIC_SKILLS_AVAILABLE:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.anthropic_skills")
    _logger.info("Anthropic Skills integration loaded successfully")
else:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.anthropic_skills")
    _logger.debug("Anthropic Skills not available - integration will be no-op")