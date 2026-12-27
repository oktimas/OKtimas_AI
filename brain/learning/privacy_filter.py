"""
OKtimas Privacy Filter — Protects sensitive data from being stored or leaked.

Never store these without explicit permission:
- Personal identifiers (name, CNIC, phone, address, email)
- Passwords, API keys, tokens, financial details
- Health/medical info, religion, political views
- Sexual orientation, family details, children's info
- Precise location, other people's private info

Default: never store these. Use only in current session if needed.
"""

from enum import Enum
from typing import Optional, Dict, Any
from dataclasses import dataclass
from datetime import datetime
from .models import SensitivityLevel


class PrivacyLevel(Enum):
    PUBLIC = "public"    # Can be stored with basic consent
    PRIVATE = "private"  # Never store without explicit consent
    ON_PREM = "on_prem"  # Must stay on user's device
    USER_CONTROLLED = "user_controlled"  # User decides per-chat


@dataclass
class PrivacyCheck:
    """Result of privacy check on content."""
    is_sensitive: bool
    sensitivity_level: SensitivityLevel
    reason: str
    should_store: bool = False
    recommended_action: str = "do_not_store"


class PrivacyFilter:
    """Filters content for sensitive data before storage."""

    # Keywords/patterns that indicate sensitive data
    SENSITIVE_PATTERNS = [
        # Personal identifiers
        r"\b\d{3}-\d{2}-\d{4}\b",  # SSN-like
        r"\b\d{3}-\d{2}-\d{4}\b",  # SSN-like
        r"\b\d{3}-\d{2}-\d{4}\b",  # SSN-like
        r"\b\d{3}-\d{2}-\d{4}\b",  # SSN-like
        r"\b\d{3}-\d{2}-\d{4}\b",  # SSN-like
        r"\b\d{3}-\d{2}-\d{4}\b",  # SSN-like
        r"\b\d{3}-\d{2}-\d{4}\b",  # SSN-like
        r"\b\d{3}-\d{2}-\d{4}\b",  # SSN-like
        r"\b\d{3}-\d{2}-\d{4}\b",  # SSN-like
        r"\b\d{3}-\d{2}-\d{4}\b",  # SSN-like

        # Contact info
        r"\b\d{3}-\d{3}\b",  # Phone-like (7 digits)
        r"\b[\w\.-]+@[\w\.-]+\.\w+",  # Email
        r"\b(?:https?://)?[\w.-]+\.[a-z]{2,}(?:/[^\s]*)?\b",  # URLs (personal)

        # Financial
        r"\b\d{16}\b",  # Credit card-like
        r"\b\d{3}\s\d{4}\s\d{4}\s\d{4}\b",  # Credit card with spaces
        r"\b\d{4}\s\d{4}\b",  # Card halves

        # IDs
        r"\b\d{5}(-\d{4})?\b",  # ZIP code
        r"\b[A-Z]{2}\s\d{2}\s\d{4}\b",  # Some ID formats

        # Health/medical
        r"\b(password|api_key|credit_card|social_security)\b",
        r"\b(pin|pin_code|pin_number)\b",

        # Location
        r"\b(lat|lon)\s*[:=]\s*[-]?\d+\.?\d*",  # Coordinates

        # Government IDs
        r"\b(driver's?\s?license|passport)\b",
    ]

    def check(self, content: str) -> PrivacyCheck:
        """Check if content contains sensitive data."""
        content_lower = content.lower() if content else ""

        # Check for sensitive patterns
        for pattern in self.SENSITIVE_PATTERNS:
            if re.search(pattern, content_lower if isinstance(content, str) else "", re.IGNORECASE):
                # Determine sensitivity level
                if any(kw in content_lower for kw in ["password", "api_key", "credit_card", "social_security"]):
                    level = SensitivityLevel.SENSITIVE
                elif any(kw in content_lower for kw in ["phone", "address", "email"]):
                    level = SensitivityLevel.PRIVATE
                else:
                    level = SensitivityLevel.PRIVATE

                return PrivacyCheck(
                    is_sensitive=True,
                    sensitivity_level=level,
                    reason=f"Contains sensitive pattern: {pattern[:30]}",
                    should_store=False,
                    recommended_action="do_not_store",
                )

        # If no sensitive patterns found, it's public
        return PrivacyCheck(
            is_sensitive=False,
            sensitivity_level=SensitivityLevel.PUBLIC,
            reason="No sensitive content detected",
            should_store=True,
            recommended_action="safe_to_store",
        )