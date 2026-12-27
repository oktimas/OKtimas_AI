"""OKtIMAS Ask-Before-Act Gate

Core framework for controlled AI agent operations.
Ensures the agent never guesses when guessing is costly, and never nags when
asking is pointless.

Framework v1.0 - 2026-10-29
"""
from .gate_core import GateDecision, ClarityCheck, RiskAssessment
from .question_manager import QuestionManager, QuestionOption
from .permission_memory import PermissionManager, PermissionState
from .audit_logger import AuditLogger, GateLogEntry
from .pause_resume import Checkpoint, PauseManager
from .preference_manager import PermissionMemory, ConsentManager

__all__ = [
    "GateDecision", "ClarityCheck", "RiskAssessment",
    "QuestionManager", "QuestionOption",
    "PermissionManager", "PermissionState",
    "AuditLogger", "GateLogEntry",
    "Checkpoint", "PauseManager",
    "PermissionMemory", "ConsentManager"
]