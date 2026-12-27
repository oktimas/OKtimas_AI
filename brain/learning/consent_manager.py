"""
OKtimas Consent Manager — Handles user consent for learning long-term memories.

Modes:
- ASK_FIRST: Always ask before saving long-term
- USER_CONTROLLED: User explicitly approves each save
- OFF: No learning (session only)

Sensitive data is NEVER stored: passwords, API keys, card numbers, Gov IDs.
"""

from enum import Enum
from dataclasses import dataclass
from typing import Optional, Dict, Any
from datetime import datetime
from .models import LearningPreference, ConsentStatus, SensitivityLevel


class ConsentMode(Enum):
    ASK_FIRST = "ask-first"
    USER_CONTROLLED = "user-controlled"
    OFF = "off"


@dataclass
class ConsentRequest:
    """Request to save a learning item."""
    content: str
    category: str  # preference, tone, format, etc.
    sensitivity: SensitivityLevel
    scope: str = "session"  # session or global
    user_approved: bool = False
    consent_mode: ConsentMode = ConsentMode.ASK_FIRST


class ConsentManager:
    """Manages user consent for learning long-term memories."""

    def __init__(self, mode: ConsentMode = ConsentMode.ASK_FIRST):
        self.mode = mode
        self._consents: Dict[str, Dict] = {}

    def check_consent(self, request: ConsentRequest) -> bool:
        """Check if user has given consent for this learning item."""
        if self.mode == ConsentMode.OFF:
            return False

        if self.mode == ConsentMode.USER_CONTROLLED:
            return request.user_approved

        # ASK_FIRST mode - in real implementation, would show dialog
        # For now, auto-approve non-sensitive content
        if request.sensitivity == SensitivityLevel.SENSITIVE:
            return False
        return True

    def record_consent(self, request: ConsentRequest, approved: bool) -> str:
        """Record user consent decision."""
        consent_id = f"{request.category}_{id(request)}"
        self._consents[consent_id] = {
            "content": request.content,
            "category": request.category,
            "sensitivity": request.sensitivity.value,
            "approved": approved,
            "timestamp": datetime.now().isoformat(),
            "scope": request.scope,
        }
        return consent_id

    def get_consent(self, consent_id: str) -> Optional[Dict]:
        """Retrieve consent record."""
        return self._consents.get(consent_id)

    def revoke_consent(self, consent_id: str) -> bool:
        """Revoke a previously given consent."""
        if consent_id in self._consents:
            self._consents[consent_id]["approved"] = False
            return True
        return False


class IncognitoMode:
    """Per-chat incognito mode - no learning saves."""

    def __init__(self):
        self._incognito_chats: set = set()

    def set_incognito(self, chat_id: str, value: bool = True):
        if value:
            self._incognito_chats.add(chat_id)
        else:
            self._incognito_chats.discard(chat_id)

    def is_incognito(self, chat_id: str) -> bool:
        return chat_id in self._incognito_chats