# -*- coding: utf-8 -*-
"""
OKTIMAS Safety & Verification Layer
Ensures outputs are safe, validated, and follow human-in-the-loop protocols.
"""
from typing import Dict, Any

class HumanApprovalGuard:
    def request_approval(self, action: Dict[str, Any]) -> bool:
        """
        Asks user for approval for high-risk actions.
        """
        print(f"\n⚠️  HIGH RISK ACTION DETECTED")
        print(f"Action: {action.get('action')}")
        print(f"Details: {action.get('details')}")
        
        # In real app: input("Approve? (y/n): ")
        # For demo: auto-deny to prevent accidents
        print("🔒 Blocked pending user approval (simulated)")
        return False

def validate_output(result: Dict[str, Any]) -> bool:
    """
    Validates output schema and safety constraints.
    """
    if not result:
        return False
    
    # Check for critical errors
    if result.get("status") == "error":
        return False
    
    # Check for sensitive data leaks (simple heuristic)
    if "password" in str(result).lower() or "api_key" in str(result).lower():
        return False

    return True

def sanitize_input(text: str) -> str:
    """
    Sanitizes input to prevent injection attacks.
    """
    if not text:
        return ""
    
    # Block dangerous characters
    dangerous_chars = [';', '&&', '||', '$', '`']
    for char in dangerous_chars:
        if char in text:
            # Replace with safe alternative
            text = text.replace(char, '_')
            
    return text
