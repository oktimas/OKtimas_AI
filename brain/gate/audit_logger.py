"""OKtIMAS Audit Logger

Logs every gate decision for audit trail."""
from enum import Enum
from dataclasses import dataclass
from typing import List, Dict, Any
from datetime import datetime


class GateAction(Enum):
    """Types of gate actions."""
    PROCEED = "proceed"
    PROCEED_AND_DISCLOSE = "proceed_and_disclose"
    ASK = "ask"
    REFUSE = "refuse"
    PREVENT = "prevent"


@dataclass
class GateLogEntry:
    """Single log entry for gate decision."""
    timestamp: str  # ISO format
    action: GateAction
    clarity_score: str  # "clear", "uncertain", "ambiguous"
    risk_tier: str  # "low", "medium", "high", "forbidden"
    question_asked: str  # The question posed to user
    user_answer: str  # User's response
    action_taken: str  # What action was taken
    undo_info: str  # How to undo the action
    user_id: str  # User identifier
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "timestamp": self.timestamp,
            "action": self.action.value,
            "clarity_score": self.clarity_score,
            "risk_tier": self.risk_tier,
            "question_asked": self.question_asked,
            "user_answer": self.user_answer,
            "action_taken": self.action_taken,
            "undo_info": self.undo_info,
            "user_id": self.user_id
        }
    
    def to_string(self) -> str:
        """Human-readable log entry."""
        return (
            f"[{self.timestamp}] {self.action.value.upper()}\n"
            f"  Clarity: {self.clarity_score}\n"
            f"  Risk: {self.risk_tier}\n"
            f"  Question: {self.question_asked}\n"
            f"  User answer: {self.user_answer}\n"
            f"  Action: {self.action_taken}\n"
            f"  Undo: {self.undo_info}\n"
        )


class AuditLogger:
    """Logs gate decisions for audit trail."""
    
    def __init__(self, log_file: str = "gate_audit.log"):
        self.log_file = log_file
        self.entries: list = []
    
    def log(self, entry: GateLogEntry) -> None:
        """Log a gate decision entry."""
        self.entries.append(entry)
        # Write to file (in real implementation)
        # with open(self.log_file, "a") as f:
        #     f.write(entry.to_string() + "\n")
    
    def get_entries(self) -> list:
        """Get all logged entries."""
        return self.entries
    
    def get_entries_by_action(self, action: str) -> list:
        """Get entries by action type."""
        return [e for e in self.entries if e.action == action]
    
    def get_recent_entries(self, hours: int = 24) -> list:
        """Get entries from last hours."""
        from datetime import datetime, timedelta
        cutoff = __import__('datetime').datetime.now() - __import__('datetime').timedelta(hours=hours)
        return [e for e in self.entries if __import__('datetime').datetime.fromisoformat(e.timestamp) > cutoff]