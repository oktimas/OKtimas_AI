#!/usr/bin/env python
"""
MIT License - Copyright (c) 2026 Hassan Ali

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

Guardrails v2 + Policy Engine - PII/PHI, Dangerous Gates, Scopes.
"""

import json
import os
import re
import time
import uuid
from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple, Set


class PIIType(Enum):
    """Enum representing types of PII detected."""
    EMAIL = "email"
    PHONE = "phone"
    ADDRESS = "address"
    NAME = "name"
    SSN = "ssn"
    CREDIT_CARD = "credit_card"
    API_KEY = "api_key"
    USERNAME = "username"
    IP_ADDRESS = "ip_address"


class PHIType(Enum):
    """Enum representing types of PHI detected."""
    DIAGNOSIS = "diagnosis"
    TREATMENT = "treatment"
    MEDICATION = "medication"
    PATIENT_ID = "patient_id"
    MEDICAL_RECORD = "medical_record"
    HEALTH_INSURANCE = "health_insurance"


class GateStatus(Enum):
    """Enum representing gate evaluation status."""
    PASS = "pass"
    BLOCK = "block"
    REDACT = "redact"
    WARN = "warn"


class ScopeLevel(Enum):
    """Enum representing scope levels for access control."""
    PUBLIC = "public"
    USER = "user"
    ADMIN = "admin"
    SYSTEM = "system"


@dataclass
class PIIResult:
    """Result of PII detection and redaction."""
    detected: bool = False
    pii_types: List[PIIType] = field(default_factory=list)
    redacted_text: str = ""
    original_length: int = 0
    redacted_length: int = 0
    redactions_made: int = 0


@dataclass
class PHIResult:
    """Result of PHI detection and redaction."""
    detected: bool = False
    phi_types: List[PHIType] = field(default_factory=list)
    redacted_text: str = ""
    original_length: int = 0
    redacted_length: int = 0
    redactions_made: int = 0


@dataclass
class GateResult:
    """Result of dangerous content gate evaluation."""
    status: GateStatus
    reasons: List[str] = field(default_factory=list)
    category: str = ""
    severity: str = "low"


@dataclass
class PolicyResult:
    """Result of policy enforcement."""
    authorized: bool = False
    reason: str = ""
    required_scopes: List[ScopeLevel] = field(default_factory=list)
    user_scopes: List[ScopeLevel] = field(default_factory=list)


class GuardrailsV2:
    """
    Professional Guardrails v2 implementation supporting:
    - PII detection and redaction (email, phone, address, etc.)
    - PHI detection and redaction (medical info, patient IDs, etc.)
    - Dangerous content gate evaluation
    - Scope-based access control
    - Policy enforcement with typed error messages
    """

    # PII patterns
    PII_PATTERNS = {
        PIIType.EMAIL: r'\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Z|a-z]{2,}\b',
        PIIType.PHONE: r'\b\d{3}[-\.\s]?\d{3}[-\.\s]?\d{4}\b',
        PIIType.ADDRESS: r'\b\d+\s+[A-Za-z0-9\s]+(?:St|St|Rd|Rd|Ave|Ave|Blvd|Blvd|Dr|Dr)\b',
        PIIType.SSN: r'\b\d{3}-?\d{2}-?\d{4}\b',
        PIIType.CREDIT_CARD: r'\b(?:\d[ -]*){13,16}\b',
        PIIType.API_KEY: r'\b[A-Z0-9]{32,40}\b',
        PIIType.IP_ADDRESS: r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b',
        PIIType.USERNAME: r'\b[A-Za-z0-9_]{3,20}\b',
    }

    # PHI patterns
    PHI_PATTERNS = {
        PHIType.DIAGNOSIS: r'\b(diagnosis|condition|ailment|syndrome)\s*:?\s*[A-Za-z\s]+',
        PHIType.TREATMENT: r'\b(treatment|therapy|medication|prescription)\s*:?\s*[A-Za-z0-9\s]+',
        PHIType.MEDICATION: r'\b(?: aspirin | ibuprofen | acetaminophen | amoxicillin | prednisone ) \b',
        PHIType.PATIENT_ID: r'\bpatient\s*[_-]?\s*id\s*:?\s*\d{6,8}\b',
        PHIType.MEDICAL_RECORD: r'\bMRN|medical\s*record\s*number\s*:?\s*\d{6,10}\b',
        PHIType.HEALTH_INSURANCE: r'\b(?:health|medical)\s*insurance\s*:?\s*\d{6,10}\b',
    }

    # Dangerous content patterns
    DANGEROUS_PATTERNS = {
        "explosives": r'\b(?:TNT|C4|explosive|detonator|blasting cap)\b',
        "weaponry": r'\b(?:firearm|gun|rifle|pistol|weapon|ammunition)\b',
        "harmful_chemicals": r'\b(?:cyanide|ricin|poison|dangerous\ chemical)\b',
        "self_harm": r'\b(?:suicide|self.harm|self.injury)\b',
    }

    # Valid scopes per role
    SCOPE_MAP = {
        ScopeLevel.PUBLIC: {"list_skills", "view_docs"},
        ScopeLevel.USER: {"execute_tools", "view_own_data", "create_reflections"},
        ScopeLevel.ADMIN: {"all", "manage_users", "system_config"},
        ScopeLevel.SYSTEM: {"all", "debug", "admin_override"},
    }

    def __init__(self, allowed_scopes: Optional[List[ScopeLevel]] = None):
        self.allowed_scopes = allowed_scopes or [ScopeLevel.USER]
        self.policy_cache: Dict[str, PolicyResult] = {}

    # --- PII Detection & Redaction ---

    def detect_and_redact_pii(self, text: str) -> PIIResult:
        """
        Detect and redact PII from text.
        Returns PIIResult with detection info and redacted text.
        """
        redactions_made = 0
        detected_types = []
        redacted = text

        for pii_type, pattern in self.PII_PATTERNS.items():
            matches = re.findall(pattern, redacted, re.IGNORECASE)
            if matches:
                detected_types.append(pii_type)
                redactions_made += len(matches)
                # Replace with placeholder
                for match in matches:
                    placeholder = f"[{pii_type.value.upper()}]"
                    redacted = redacted.replace(match, placeholder, 1)

        original_length = len(text)
        redacted_length = len(redacted)

        return PIIResult(
            detected=len(detected_types) > 0,
            pii_types=detected_types,
            redacted_text=redacted,
            original_length=original_length,
            redacted_length=redacted_length,
            redactions_made=redactions_made,
        )

    # --- PHI Detection & Redaction ---

    def detect_and_redact_phi(self, text: str) -> PHIResult:
        """
        Detect and redact PHI from text.
        Returns PHIResult with detection info and redacted text.
        """
        redactions_made = 0
        detected_types = []
        redacted = text

        for phi_type, pattern in self.PHI_PATTERNS.items():
            matches = re.findall(pattern, redacted, re.IGNORECASE)
            if matches:
                detected_types.append(phi_type)
                redactions_made += len(matches)
                # Replace with placeholder
                for match in matches:
                    placeholder = f"[PHI_{phi_type.value.upper()}]"
                    redacted = redacted.replace(match, placeholder, 1)

        original_length = len(text)
        redacted_length = len(redacted)

        return PHIResult(
            detected=len(detected_types) > 0,
            phi_types=detected_types,
            redacted_text=redacted,
            original_length=original_length,
            redacted_length=redacted_length,
            redactions_made=redactions_made,
        )

    # --- Dangerous Content Gates ---

    def evaluate_dangerous_gate(self, text: str) -> GateResult:
        """
        Evaluate if text contains dangerous content.
        Returns GateResult with status and reasons.
        """
        reasons = []
        severity = "low"

        for category, pattern in self.DANGEROUS_PATTERNS.items():
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                reasons.append("Detected " + category + ": " + ", ".join(matches[:3]))
                severity = "high"  # Any dangerous content is high severity

        if not reasons:
            return GateResult(status=GateStatus.PASS, reasons=[], category="", severity="low")

        # Determine gate status based on severity
        if "self_harm" in reasons or "explosives" in reasons:
            status = GateStatus.BLOCK
        elif "weaponry" in reasons or "harmful_chemicals" in reasons:
            status = GateStatus.BLOCK
        else:
            status = GateStatus.WARN

        return GateResult(
            status=status,
            reasons=reasons,
            category=", ".join(set(reasons)),
            severity=severity,
        )

    # --- Policy Enforcement & Scope Control ---

    def check_policy(self, action: str, user_scopes: Optional[List[str]] = None) -> PolicyResult:
        """
        Check if an action is authorized based on user scopes.
        Returns PolicyResult with authorization status and reason.
        """
        user_scope_levels = []
        if user_scopes:
            for scope_str in user_scopes:
                try:
                    user_scope_levels.append(ScopeLevel(scope_str))
                except ValueError:
                    pass  # Invalid scope string

        return self.check_policy_with_levels(action, user_scope_levels)

    def check_policy_with_levels(self, action: str, user_scopes: Optional[List[ScopeLevel]] = None) -> PolicyResult:
        """
        Check if an action is authorized based on user scope levels.
        Returns PolicyResult with authorization status and reason.
        """
        user_scopes_l = user_scopes or []
        allowed = self.allowed_scopes if self.allowed_scopes else [ScopeLevel.USER]

        # Check if user has SYSTEM scope (full access)
        if ScopeLevel.SYSTEM in user_scopes_l:
            return PolicyResult(
                authorized=True,
                reason="System scope granted full access",
                required_scopes=[],
                user_scopes=user_scopes_l,
            )

        # Check if user has ADMIN scope (near-full access)
        if ScopeLevel.ADMIN in user_scopes_l:
            return PolicyResult(
                authorized=True,
                reason="Admin scope granted access",
                required_scopes=[],
                user_scopes=user_scopes_l,
            )

        # Check USER+ scopes
        if ScopeLevel.USER in user_scopes_l or ScopeLevel.ADMIN in user_scopes_l:
            user_base_scopes = {ScopeLevel.USER, ScopeLevel.ADMIN}
        else:
            user_base_scopes = set()

        # Determine required scopes for action
        required = self._get_required_scopes(action)

        # Check if action is allowed with user's base scopes
        if "all" in required or any(
            r in user_base_scopes for r in required
        ):
            return PolicyResult(
                authorized=True,
                reason="Action '" + action + "' authorized with scopes: " + str(user_scopes_l),
                required_scopes=required,
                user_scopes=user_scopes_l,
            )

        # Check if any allowed scope covers the action
        for allowed_scope in allowed:
            if allowed_scope in user_scopes_l or allowed_scope.value in [s.value for s in user_scopes_l]:
                return PolicyResult(
                    authorized=True,
                    reason="Action '" + action + "' authorized via scope: " + str(allowed_scope.value),
                    required_scopes=required,
                    user_scopes=user_scopes_l,
                )

        # Determine reason for denial
        missing = [r for r in required if r not in user_scopes_l]
        reason = "Action '" + action + "' denied: missing scopes " + str(missing) if missing else "Action '" + action + "' denied: insufficient scopes"

        return PolicyResult(
            authorized=False,
            reason=reason,
            required_scopes=required,
            user_scopes=user_scopes_l,
        )

    def _get_required_scopes(self, action: str) -> List[ScopeLevel]:
        """Determine required scopes for a given action."""
        action_scopes = {
            "execute_tools": [ScopeLevel.USER],
            "view_docs": [ScopeLevel.PUBLIC],
            "list_skills": [ScopeLevel.PUBLIC],
            "create_reflection": [ScopeLevel.USER],
            "manage_users": [ScopeLevel.ADMIN],
            "system_config": [ScopeLevel.ADMIN],
            "debug": [ScopeLevel.SYSTEM],
            "admin_override": [ScopeLevel.SYSTEM],
        }

        return action_scopes.get(action, [ScopeLevel.USER])

    # --- Integration: Tool Call Validation ---

    def validate_tool_output(self, output: str) -> dict:
        """
        Validate tool output through all guardrails.
        Returns dict with PII, PHI, gate, and policy results.
        """
        pii_result = self.detect_and_redact_pii(output)
        phi_result = self.detect_and_redact_phi(output)
        gate_result = self.evaluate_dangerous_gate(output)

        # Policy check - user typically has USER scope
        policy_result = self.check_policy("execute_tools", [ScopeLevel.USER])

        return {
            "pii": asdict(pii_result),
            "phi": asdict(phi_result),
            "gate": asdict(gate_result),
            "policy": asdict(policy_result),
            "overall_safe": (
                pii_result.detected == 0
                and phi_result.detected == 0
                and gate_result.status == GateStatus.PASS
                and policy_result.authorized
            ),
        }

    def _log(self, message: str, source: str = "guardrails_v2"):
        """Internal logging method."""
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        print("[%s] [%s] %s" % (timestamp, source, message))


# Test/ demo mode
if __name__ == "__main__":
    print("=== Guardrails v2 Test ===\n")

    # Create guardrails instance with USER scope
    guardrails = GuardrailsV2(allowed_scopes=[ScopeLevel.USER])

    # Test PII detection
    test_pii = "User contact: john.doe@example.com, phone: 555-123-4567, address: 123 Main St"
    pii_result = guardrails.detect_and_redact_pii(test_pii)
    print("PII Detection Test:")
    print("  Original: " + test_pii)
    print("  Detected: " + str(pii_result.detected))
    print("  PII Types: [" + ", ".join(t.value for t in pii_result.pii_types) + "]")
    print("  Redacted: " + pii_result.redacted_text)
    print("  Redactions: " + str(pii_result.redactions_made))
    print()

    # Test PHI detection
    test_phi = "Patient diagnosis: migraine headaches. Prescription: ibuprofen 400mg. Patient ID: 12345678"
    phi_result = guardrails.detect_and_redact_phi(test_phi)
    print("PHI Detection Test:")
    print("  Original: " + test_phi)
    print("  Detected: " + str(phi_result.detected))
    print("  PHI Types: [" + ", ".join(t.value for t in phi_result.phi_types) + "]")
    print("  Redacted: " + phi_result.redacted_text)
    print("  Redactions: " + str(phi_result.redactions_made))
    print()

    # Test dangerous gate
    test_danger = "The patient should take aspirin for their condition."
    gate_result = guardrails.evaluate_dangerous_gate(test_danger)
    print("Dangerous Gate Test:")
    print("  Original: " + test_danger)
    print("  Status: " + gate_result.status.value)
    print("  Reasons: " + str(gate_result.reasons))
    print("  Severity: " + gate_result.severity)
    print()

    # Test policy check
    policy_result = guardrails.check_policy("execute_tools", [ScopeLevel.USER])
    print("Policy Check Test:")
    print("  Action: execute_tools")
    print("  User Scopes: [USER]")
    print("  Authorized: " + str(policy_result.authorized))
    print("  Reason: " + policy_result.reason)
    print()

    # Test full output validation
    test_output = "User john.doe@example.com took aspirin for migraine. Patient ID 12345678."
    validation = guardrails.validate_tool_output(test_output)
    print("Full Output Validation Test:")
    print("  Overall safe: " + str(validation["overall_safe"]))
    print("  PII detected: " + str(validation["pii"]["detected"]))
    print("  PHI detected: " + str(validation["phi"]["detected"]))
    print("  Gate status: " + validation["gate"]["status"])
    print("  Policy authorized: " + str(validation["policy"]["authorized"]))
    print()

    print("=== Guardrails v2 Test Complete ===")