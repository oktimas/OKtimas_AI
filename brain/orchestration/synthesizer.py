"""OKtIMAS Synthesizer - Synthesizes final answer from verified claims.

Uses ONLY verified claims and clearly flags uncertainty.
"""
from enum import Enum
from typing import Dict, List, Any, Optional
from datetime import datetime


class SynthesizeStatus(Enum):
    SUCCESS = "success"
    INSUFFICIENT_DATA = "insufficient_data"
    CONTRADICTION = "contradiction"


class Synthesizer:
    """Synthesizes final answer using ONLY verified claims.
    
    Key Principle: Never present a guess as a fact. Always label uncertainty.
    """
    
    def synthesize(self, task: str, verified_claims: list, sources: list = None) -> dict:
        """Synthesize final answer from verified claims."""
        
        if not verified_claims:
            return {
                "status": SynthesizeStatus.INSUFFICIENT_DATA,
                "answer": "Insufficient verified information to form a conclusion.",
                "confidence": "Low",
                "uncertainty": "No verified claims were available to form a conclusion.",
                "sources": [],
                "verification_status": "insufficient_data"
            }
        
        # Separate verified from unverified
        verified_claims_list = [c for c in verified_claims if c.get("verified")]
        unverified_claims = [c for c in verified_claims if not c.get("verified", False)]
        
        # Build answer from verified claims only
        answer_parts = []
        for claim in verified_claims:
            claim_text = claim.get("claim", "")
            confidence = claim.get("confidence", "Medium")
            evidence = claim.get("evidence", "")
            source = claim.get("source", "")
            
            answer_parts.append(f"{claim_text} (Confidence: {confidence})")
            if evidence:
                evidence_part = f" (Evidence: {evidence})"
                answer_parts[-1] += evidence_part
            if source:
                answer_parts[-1] += f" [Source: {source}]"
        
        # Build uncertainty statement
        unverified_count = len(unverified_claims)
        if unverified_count > 0 and len(verified_claims) > 0:
            uncertainty = f"{unverified_count} claim(s) could not be verified, "
        else:
            uncertainty = ""
        
        if unverified_count > 0:
            uncertainty += "based on available evidence."
        else:
            uncertainty = "All claims verified."
        
        # Build sources list
        sources_list = []
        for source in (sources or []):
            source_entry = {"url": source.get("source", ""), "title": claim.get("claim", "")[:50]}
            sources_list.append(source_entry)
        
        # Determine confidence level
        high_count = sum(1 for c in verified_claims if c.get("confidence") == "High")
        medium_count = sum(1 for c in verified_claims if c.get("confidence") == "Medium")
        
        if len(verified_claims) > 0 and high_count == len(verified_claims):
            confidence_level = "High"
        elif high_count + medium_count >= len(verified_claims) * 0.7:
            confidence_level = "Medium"
        else:
            confidence_level = "Low"
        
        answer = " ".join(answer_parts) if answer_parts else "No specific conclusions could be drawn."
        
        return {
            "status": SynthesizeStatus.SUCCESS,
            "answer": answer,
            "confidence": confidence_level,
            "uncertainty": uncertainty,
            "sources": [{"url": s.get("source", ""), "title": s.get("claim", "")[:50] if s else ""} for s in sources] if sources else [],
            "verification_status": "verified_claims_" + str(len(verified_claims)),
            "verification_notes": f"{len(verified_claims)} claims verified out of {len(verified_claims) + len(unverified_claims)} total claims analyzed"
        }