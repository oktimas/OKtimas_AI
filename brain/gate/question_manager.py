"""OKtIMAS Question Manager

Handles asking the user for confirmation with proper format and guidelines."""
from enum import Enum
from dataclasses import dataclass
from typing import List, Optional, Dict
from datetime import datetime


class QuestionType(Enum):
    """Types of questions the gate can ask."""
    CLARIFICATION = "clarification"  # Missing info needed
    RISK_CONFIRMATION = "risk_confirmation"  # High-risk action confirmation
    PERMISSION = "permission"  # Consent for action
    PREVENTION = "prevention"  # Preventing risky action


@dataclass
class QuestionOption:
    """A choice presented to the user."""
    text: str  # Display text for the option
    action: str  # What happens if selected
    description: str = ""  # Brief description of consequence
    is_recommended: bool = False  # Is this the recommended option


@dataclass
class QuestionResult:
    """Result of asking the user."""
    selected_option: int  # Index of selected option
    user_text: str = ""  # For "Other" option
    accepted: bool = False  # Whether user accepted or cancelled


class QuestionManager:
    """Manages asking the user for confirmation."""
    
    def __init__(self):
        self.asked_since_session_start: int = 0
        self.asked_same_question: set = set()  # Track questions asked
    
    def should_ask(self, question_hash: str, session_id: str) -> bool:
        """Check if we should ask this question (anti-annoyance)."""
        # Don't ask the same question twice in a session
        if question_hash in self.asked_same_question:
            return False
        
        # Limit questions - max 4 per session for non-critical actions
        if self.asked_since_session_start >= 4 and not self._is_critical():
            return False
        
        return True
    
    def record_question(self, question_hash: str) -> None:
        """Mark a question as asked."""
        self.asked_same_question.add(question_hash)
        self.asked_since_session_start += 1
    
    def _is_critical(self) -> bool:
        """Check if the current context is critical enough to exceed question limit."""
        # In a real implementation, check if the action is critical
        return False
    
    def format_question(self, question_text: str, options: list) -> str:
        """Format the question for display to the user."""
        lines = [question_text]
        for i, option in enumerate(options):
            marker = "★" if option.get("is_recommended", False) else " "
            line = f"{marker} {i+1}. {option['text']} - {option.get('description', '')}"
            lines.append(line)
        lines.append("")
        lines.append("Please respond with the number (1-{}), 'other', or 'cancel'.".format(len(options)))
        return "\n".join(lines)
    
    def parse_response(self, user_input: str, options_count: int) -> dict:
        """Parse the user's response to the question."""
        result = {"selected": None, "text": "", "accepted": False}
        
        # Check for cancel
        if user_input.lower() in ["cancel", "no", "no thanks", "n"]:
            return {"selected": None, "text": "", "accepted": False}
        
        # Check for cancel
        if user_input.lower() in ["yes", "yes please", "ok", "okay"]:
            return {"selected": 0, "text": "", "accepted": True}
        
        # Try as number
        try:
            num = int(user_input.strip())
            if 1 <= num <= options_count:
                return {"selected": num, "text": "", "accepted": True}
        except (ValueError, TypeError):
            pass
        
        # Check for "other"
        if user_input.lower() == "other":
            return {"selected": "other", "text": user_input, "accepted": True}
        
        return result