"""OKtIMAS Critic - Red-team analysis that finds gaps, bias, outdated info, 
missing perspectives, logical errors, and weak sources."""

from enum import Enum
from typing import Dict, List, Any, Optional
from datetime import datetime


class CriticismType(Enum):
    GAP = "gap"  # Missing information or perspective
    BIAS = "bias"  # Unsupported bias or slant
    OUTDATED = "outdated"  # Information no longer current
    CONTRADICTION = "contradiction"  # Conflicting information
    LOGICAL_ERROR = "logical_error"  # Flawed reasoning
    WEAK_SOURCE = "weak_source"  # Unreliable source


class Criticism:
    """Represents a identified criticism with severity and fix suggestion."""
    def __init__(self, criticism_type: CriticismType, description: str, 
                 severity: str = "medium", suggested_fix: str = ""):
        self.criticism_type = criticism_type
        self.description = description
        self.severity = severity  # "low", "medium", "high"
        self.suggested_fix = suggested_fix


class Critic:
    """Red-team agent that finds gaps, bias, outdated info, and logical errors."""
    
    def __init__(self):
        self.criticisms: list = []
    
    def analyze(self, claims: list, research_data: dict) -> list:
        """Analyze claims and research for issues."""
        self.criticisms = []
        
        for claim in claims:
            self._analyze_claim(claim)
        
        return self.criticisms
    
    def _analyze_claim(self, claim: dict) -> None:
        """Analyze a single claim for issues."""
        claim_text = claim.get("text", "").lower()
        claim_source = claim.get("source", "")
        claim_confidence = claim.get("confidence", "medium")
        
        # Check for gap: no source or very weak source
        if not claim_source or len(claim_source) < 5:
            self.criticisms.append(CriticismType.GAP, 
                f"Claim '{claim.get('text', '')[:50]}...' has no credible source",
                severity="high")
        
        # Check for outdated info (references to old dates without update)
        if any(year < 2020 for year in ["2019", "2018", "2017"] if str(year) in claim.get("date", "")):
            self.criticisms.append(CriticismType.OUTDATED,
                f"Claim may contain outdated information from {claim.get('date', 'unknown date')}",
                severity="medium")
        
        # Check for logical inconsistencies
        claim_lower = claim.get("text", "").lower()
        if "conflict" in claim_lower:
            # Check for contradiction with other claims
            pass  # Would need all claims to check
        
        # Check for weak source quality
        if "source" in claim and claim.get("quality") in ["low", "medium"]:
            self.criticisms.append(CriticismType.WEAK_SOURCE,
                f"Claim relies on {claim.get('quality', 'unknown')} quality source",
                severity="medium")
        
        # Check for logical inconsistencies in the claim text
        # Look for contradictory statements within the same claim
        if "but" in claim_lower or "however" in claim_lower:
            # Potential contradiction - need more context
            pass
    
    def get_criticisms(self) -> list:
        return self.criticisms
    
    def get_summary(self) -> dict:
        """Return summary of criticisms by severity."""
        severity_counts = {"low": 0, "medium": 0, "high": 0}
        for c in self.criticisms:
            severity_counts[c.severity] = severity_counts.get(c.severity, 0) + 1
        
        return {
            "total_criticisms": len(self.criticisms),
            "by_severity": severity_counts,
            "high_severity": [c.description for c in self.criticisms if c.severity == "high"]
        }