"""Skill packs ported from Anthropic's claude-agent-sdk-demos, upgraded for OKTIMAS."""
from .registry import activate, discover, get_skill, list_skills, search
from . import (automation, briefing, docx_tools, email_intel, pdf_tools,
               research_pack, xlsx_tools)

__all__ = [
    "activate", "discover", "get_skill", "list_skills", "search",
    "automation", "briefing", "docx_tools", "email_intel", "pdf_tools",
    "research_pack", "xlsx_tools",
]
