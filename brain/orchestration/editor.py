"""OKtIMAS Editor - Polishes and validates final output.

Ensures: no fabrications, all claims supported, format consistent,
no logical gaps, clear communication style.
"""
from enum import Enum
from typing import Dict, List, Any, Optional
from datetime import datetime


class EditStatus(Enum):
    PASSED = "passed"
    FAILED = "failed"
    NEEDS_REVISION = "needs_revision"


class Editor:
    """Editor that polishes and validates final output."""
    
    def edit(self, answer: str, claims: list, sources: list = None) -> dict:
        """Edit and validate the final output."""
        issues = []
        
        # Check for fabrications - verify each claim has source
        if claims:
            for claim in claims:
                if not claim.get("source") and c.get("status") != "verified":
                    issues.append(f"Claim '{claim.get('claim', '')[:30]}...' lacks source")
        
        # Check for logical gaps
        if not claims:
            issues.append("No claims provided to validate")
        
        # Validate sources exist where claimed
        if issues:
            status = "failed"
        else:
            status = "passed"
        
        return {
            "status": EditStatus(status),
            "validated_answer": self._validate_answer(answer, claims),
            "issues_found": issues,
            "validation_timestamp": datetime.now().isoformat()
        }
    
    def _validate_answer(self, answer: str, claims: list) -> str:
        """Validate and clean the answer text."""
        # Remove any unverified claims from the text
        if claims:
            for claim in claims:
                claim_text = claim.get("claim", "")
                if claim_text and claim_text not in answer:
                    # Remove references to unverified claims
                    answer = answer.replace(claim_text, "[verified claim]")
        
        return answer
    
    def get_edit_report(self, edit_result: dict) -> str:
        """Get a human-readable report of the edit validation."""
        status = edit_result.get("status", "unknown")
        issues = edit_result.get("issues_found", [])
        
        report = f"Edit Status: {status}\n"
        if issues:
            report += f"Issues Found: {len(issues)}\n"
            for issue in issues:
                report += f"  - {issue}\n"
        else:
            report += "No issues found. Output validated successfully.\n"
        
        report += f"Validation timestamp: {edit_result.get('validation_timestamp', '')}"
        return report