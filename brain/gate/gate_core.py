"""OKtIMAS Ask-Before-Act Gate Core"""

from enum import Enum, auto
from dataclasses import dataclass
from typing import Optional, Literal
from datetime import datetime


class GateDecision(Enum):
    """Decision outcomes for the gate."""
    PROCEED = "proceed"           # Safe to proceed, no confirmation needed
    PROCEED_AND_DISCLOSE = "proceed_and_disclose"  # Proceed but inform user
    ASK = "ask"  # Need user confirmation
    REFUSE = "refuse"  # Cannot proceed, must ask user


class ClarityStatus(Enum):
    """Clarity assessment levels."""
    CLEAR = "clear"
    UNCERTAIN = "uncertain"
    AMBIGUOUS = "ambiguous"


class RiskLevel(Enum):
    """Risk classification levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    FORBIDDEN = "forbidden"


@dataclass
class ClarityCheck:
    """Result of clarity analysis."""
    is_clear: bool
    reason: str
    missing_params: list = None
    ambiguity_reason: str = ""
    suggested_defaults: dict = None


@dataclass
class RiskAssessment:
    """Risk assessment result."""
    level: RiskLevel
    reversible: bool
    reversible_description: str
    blast_radius: str  # "single", "many", "system", "others"
    cost_risk: str  # "low", "moderate", "high"
    privacy_risk: bool
    security_risk: bool
    confidence: str  # "low", "medium", "high"
    rationale: str


@dataclass
class GateDecisionResult:
    """Result of gate decision."""
    decision: str  # one of GateDecision values
    clarity: ClarityCheck
    risk: RiskAssessment
    question: Optional[str] = None  # If ASK decision
    options: list = None  # For ASK decision
    reason: str = ""  # Reason for the decision


class GateResult:
    """Result of gate evaluation with action recommendation."""
    def __init__(self, decision: str, proceed_action: bool = False,
                 details: dict = None, user_approval_needed: bool = False):
        self.decision = decision
        self.proceed_action = proceed_action
        self.details = details or {}
        self.user_approval_needed = user_approval_needed