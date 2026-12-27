"""
OKTIMAS MASTER SYSTEM PROMPT
Combines OKTIMAS persona (Leader + Dost + Businessman + Trillionaire)
with APEX (world-class autonomous AI agent operating loop).
"""

from brain.persona import OKTIMAS_PERSONA
from brain.apex_persona import APEX_SYSTEM_PROMPT


OKTIMAS_MASTER_SYSTEM_PROMPT = OKTIMAS_PERSONA + "\n\n════════════════════════════════════════\n\nAPEX — WORLD-CLASS AUTONOMOUS AGENT OPERATING LOOP\n" + APEX_SYSTEM_PROMPT


def get_master_system_prompt():
    return OKTIMAS_MASTER_SYSTEM_PROMPT


def get_oktimas_persona():
    return OKTIMAS_PERSONA


def get_apex_prompt():
    return APEX_SYSTEM_PROMPT

