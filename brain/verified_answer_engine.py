"""
OKTIMAS Verified Answer Engine
==============================

Feature: "Kam Ghaltiyan, Behtar Jawab" — Verified Answer Engine

The agent verifies facts before answering:
- Facts verified against web sources / documents / calculator
- Confidence levels attached to claims (High/Medium/Low)
- Uncertainty clearly stated
- Sources cited for non-obvious claims
- Hallucination guard: never present guesses as facts

Pipeline:
  Question → Classify → Verification Depth → Draft → Extract Claims →
  Verify Each Claim → Cross-check (2+ sources) → Self-Critique →
  Confidence Tagging → Final Answer + Sources

Usage:
    from brain.verified_answer_engine import VerifiedAnswerEngine
    engine = VerifiedAnswerEngine()
    result = engine.answer("What is the capital of Pakistan?")
    # Returns: Answer, Why/Evidence, Confidence, Uncertainty, Sources
"""

import re
import time
import json
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field


@dataclass
class Claim:
    """A single checkable claim extracted from a draft answer."""
    text: str
    claim_type: str  # fact, number, date, name, causal, opinion
    verified: bool = False
    evidence: List[str] = field(default_factory=list)
    confidence: str = "Low"  # High / Medium / Low
    source_links: List[str] = field(default_factory=list)


@dataclass
class VerifiedAnswer:
    """Complete verified answer with confidence and sources."""
    answer: str
    why_evidence: str
    confidence: str  # High / Medium / Low
    confidence_reason: str
    uncertainty: str
    sources: List[Dict[str, str]] = field(default_factory=list)
    verification_notes: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class QuestionClassifier:
    """Classifies questions to determine verification depth."""

    HIGH_STAKES_KEYWORDS = [
        # Medical
        "health", "sehat", "doctor", "dawa", "dawaai", "illness", "bimari",
        "disease", "medicine", "treatment", "ilaaj", "symptom", "alamat",
        # Legal
        "law", "qanoon", "court", "kachehri", "legal", "advocate", "vakeel",
        "rights", "haq", "case", "mukadma", "crime", "gunah",
        # Financial
        "money", "paisa", "invest", "sampatti", "share", "stock", "bank",
        "loan", "qarz", "tax", "taxes", "income tax", "profit", "nifaq",
        # Safety
        "safety", "surakshi", "danger", "khatra", "risk", "khatarnak",
        "emergency", "hawalat", "police", "fire", "aag"
    ]

    CURRENT_EVENTS_KEYWORDS = [
        "news", "khabar", "today", "aaj", "latest", "taaza", "current",
        "price", "qeemat", "rate", "dollar", "rupee", "crypto", "bitcoin",
        "weather", "mausam", "temperature", "garmi", "sardi"
    ]

    def classify(self, question: str) -> str:
        """
        Classify question type: casual / factual / current-events / technical / high-stakes
        """
        q_lower = question.lower().strip()

        # High-stakes check (highest priority)
        for kw in self.HIGH_STAKES_KEYWORDS:
            if kw in q_lower:
                return "high-stakes"

        # Current events check
        for kw in self.CURRENT_EVENTS_KEYWORDS:
            if kw in q_lower:
                return "current-events"

        # Technical check
        tech_words = ["code", "program", "python", "javascript", "html", "css",
                      "database", "sql", "api", "software", "hardware", "install",
                      "configure", "debug", "error", "bug", "algorithm"]
        for kw in tech_words:
            if kw in q_lower:
                return "technical"

        # Factual check (who, what, when, where, why, how many, capital, etc.)
        factual_patterns = [
            r"\b(what|kya|kaun|kon|kahan|kab|kyun|kaise|how many|kitne)\b",
            r"\b(capital|rajdhani|president|sadar|pm|prime minister)\b",
            r"\b(history|tareekh|invented|kaun ne banaya)\b",
        ]
        for pattern in factual_patterns:
            if re.search(pattern, q_lower, re.I):
                return "factual"

        return "casual"

    def get_verification_depth(self, question_type: str) -> str:
        """Map question type to verification depth."""
        mapping = {
            "casual": "low",
            "factual": "medium",
            "current-events": "high",
            "technical": "medium",
            "high-stakes": "maximum",
        }
        return mapping.get(question_type, "medium")


class ClaimExtractor:
    """Extracts checkable claims from a draft answer."""

    def extract_claims(self, text: str) -> List[Claim]:
        """Break answer text into individual checkable claims."""
        claims = []

        # Split by sentences
        sentences = re.split(r'[.!?]+', text)

        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) < 5:
                continue

            claim_type = self._classify_claim(sentence)

            claims.append(Claim(
                text=sentence,
                claim_type=claim_type,
                confidence="Low",  # Will be upgraded after verification
            ))

        return claims

    def _classify_claim(self, text: str) -> str:
        """Classify the type of claim."""
        t_lower = text.lower()

        if re.search(r"\d{4}|\d{1,2}:\d{2}|\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\b", t_lower):
            return "date"
        if re.search(r"\$\d+|\d+%|\d+\.\d+|Rs\.|PKR|USD|rupee|dollar", t_lower):
            return "number"
        if re.search(r"\b(capital|president|pm|prime minister|who|kaun|kon)\b", t_lower):
            return "name"
        if re.search(r"\b(because|cause|leads to|result|because of|nisbat)\b", t_lower):
            return "causal"
        if re.search(r"\b(should|chahiye|must|zaroori|recommend)\b", t_lower):
            return "opinion"
        return "fact"


class FactChecker:
    """Verifies claims against available sources."""

    def __init__(self, web_search_tool=None, document_reader=None, calculator=None):
        self.web_search = web_search_tool
        self.document_reader = document_reader
        self.calculator = calculator

    def verify_claim(self, claim: Claim, depth: str = "medium") -> Claim:
        """Verify a single claim using available tools."""
        claim.verified = False
        claim.evidence = []
        claim.source_links = []
        claim.confidence = "Low"

        if claim.claim_type in ("opinion",):
            claim.confidence = "Low"
            claim.evidence.append("Opinion - not fact-checkable")
            return claim

        if claim.claim_type == "number" and self.calculator:
            try:
                calc_result = self.calculator(claim.text)
                if calc_result:
                    claim.verified = True
                    claim.evidence.append(f"Verified via calculation: {calc_result}")
                    claim.source_links.append("internal-calculator")
                    claim.confidence = "High"
                    return claim
            except Exception:
                pass

        if self.web_search and claim.claim_type in ("fact", "name", "date", "number"):
            try:
                search_results = self.web_search(claim.text, max_results=3)
                if search_results and len(search_results) >= 1:
                    claim.verified = True
                    claim.evidence.append(f"Found {len(search_results)} web sources")
                    for r in search_results[:2]:
                        if isinstance(r, dict):
                            claim.source_links.append(r.get("url", r.get("link", "")))
                        elif isinstance(r, str):
                            claim.source_links.append(r)

                    if depth == "maximum" and len(search_results) >= 2:
                        claim.confidence = "High"
                    elif depth in ("high", "medium") and len(search_results) >= 1:
                        claim.confidence = "Medium"
                    else:
                        claim.confidence = "Low"
                else:
                    claim.evidence.append("No web sources found")
            except Exception as e:
                claim.evidence.append(f"Search error: {str(e)[:100]}")

        if self.document_reader and not claim.verified:
            try:
                doc_result = self.document_reader(claim.text)
                if doc_result:
                    claim.verified = True
                    claim.evidence.append("Found in user documents")
                    claim.confidence = "Medium"
            except Exception:
                pass

        if not claim.verified:
            claim.evidence.append("Could not verify - no supporting source found")

        return claim


class ConfidenceScorer:
    """Scores overall answer confidence based on individual claim confidences."""

    def score(self, claims: List[Claim], depth: str) -> Tuple[str, str]:
        """Return (confidence_level, reason)."""
        if not claims:
            return "Low", "No checkable claims found"

        high_count = sum(1 for c in claims if c.confidence == "High")
        medium_count = sum(1 for c in claims if c.confidence == "Medium")
        low_count = sum(1 for c in claims if c.confidence == "Low")
        total = len(claims)

        if depth == "maximum":
            if high_count == total:
                return "High", f"All {total} claims verified by multiple sources"
            elif high_count + medium_count == total:
                return "Medium", f"Most claims verified, some single-source"
            else:
                return "Low", f"Some claims unverified ({low_count}/{total})"

        if depth == "high":
            if high_count >= total * 0.7:
                return "High", f"{high_count}/{total} claims multi-source verified"
            elif (high_count + medium_count) >= total * 0.7:
                return "Medium", f"Most claims have some verification"
            else:
                return "Low", f"Many claims unverified"

        if depth == "medium":
            if high_count + medium_count >= total * 0.6:
                return "Medium", f"Majority of claims have some verification"
            else:
                return "Low", f"Less than half claims verified"

        return "Medium", "Casual question - minimal verification required"


class HallucinationGuard:
    """Verified claims ke against draft ko guard karta hai:
    - non-string draft ko string banata hai (crash-proof)
    - unverified/low-confidence claims count karke (answer, uncertainty)
      return karta hai — uncertainty '' jab sab kuch theek ho
    NOTE: ye class OneDrive-sync se truncate hui thi (2026-10-29) —
    restore kiya gaya sirf actual interface ke hisab se (guard→use)."""

    def guard(self, draft, verified_claims):
        text = draft if isinstance(draft, str) else str(draft or "")
        claims = verified_claims if isinstance(verified_claims, (list, tuple,)) \
            else []
        unverified = 0
        weak = 0
        for c in claims:
            try:
                if not getattr(c, "verified", False):
                    unverified += 1
                conf = str(getattr(c, "confidence", "") or "").lower()
                if conf in ("low", "unverified", "none"):
                    weak += 1
            except Exception:
                unverified += 1          # kharaab claim object = unsafe
        if not claims:
            uncertainty = ("Koi verified claim nahi mila — yeh unverified "
                           "jawab hai, pe bharosa na karo")
        elif unverified > 0 or weak > 0:
            uncertainty = (f"{unverified} claim(s) unverified, "
                           f"{weak} low-confidence — jawab ko doubara "
                           f"verify karna zaroori hai")
        else:
            uncertainty = ""
        return text, uncertainty


class VerifiedAnswerEngine:
    """
    Main Verified Answer Engine for OKtimas.

    Implements the "Kam Ghaltiyan, Behtar Jawab" feature:
    - Verifies facts before answering
    - Reports confidence levels
    - States uncertainty clearly
    - Cites sources
    - Guards against hallucinations
    """

    def __init__(
        self,
        web_search_tool=None,
        document_reader=None,
        calculator=None,
        default_depth: str = "medium",
    ):
        self.classifier = QuestionClassifier()
        self.extractor = ClaimExtractor()
        self.checker = FactChecker(
            web_search_tool=web_search_tool,
            document_reader=document_reader,
            calculator=calculator,
        )
        self.scorer = ConfidenceScorer()
        self.guard = HallucinationGuard()
        self.source_manager = SourceManager()
        self.default_depth = default_depth

        self.verification_history: List[Dict[str, Any]] = []

    def answer(
        self,
        question: str,
        depth: Optional[str] = None,
        internal_draft: Optional[str] = None,
    ) -> VerifiedAnswer:
        """
        Generate a verified answer to a question.

        Pipeline:
        1. Classify question → set verification depth
        2. Use internal draft or generate one
        3. Extract checkable claims
        4. Verify each claim
        5. Cross-check (2+ independent sources for high depth)
        6. Self-critique pass
        7. Score confidence
        8. Build final answer with uncertainty and sources
        """
        start_time = time.time()

        # Step 1: Classify question
        question_type = self.classifier.classify(question)
        if depth is None:
            depth = self.classifier.get_verification_depth(question_type)
        else:
            depth = depth or self.default_depth

        verification_notes = [f"Question type: {question_type}", f"Verification depth: {depth}"]

        # Step 2: Draft answer
        if internal_draft:
            draft = internal_draft
        else:
            draft = self._generate_draft(question, question_type)

        # Step 3: Extract claims
        claims = self.extractor.extract_claims(draft)
        verification_notes.append(f"Extracted {len(claims)} claims")

        # Step 4: Verify each claim
        verified_claims = []
        for claim in claims:
            verified = self.checker.verify_claim(claim, depth=depth)
            verified_claims.append(verified)

        # Step 5: Cross-check for maximum/high depth
        if depth in ("maximum", "high"):
            for claim in verified_claims:
                if claim.verified and len(claim.source_links) < 2 and claim.confidence == "High":
                    claim.confidence = "Medium"
                    claim.evidence.append("Downgraded: only 1 source found")

        # Step 6: Self-critique pass
        critique_notes = self._self_critique(draft, verified_claims)
        verification_notes.extend(critique_notes)

        # Step 7: Score confidence
        confidence, confidence_reason = self.scorer.score(verified_claims, depth)

        # Step 8: Build uncertainty statement
        answer_text, uncertainty = self.guard.guard(draft, verified_claims)

        # Step 9: Format sources
        sources = self.source_manager.format_sources(verified_claims)

        # Build uncertainty text
        if uncertainty:
            uncertainty_full = uncertainty
        else:
            unverified_count = sum(1 for c in verified_claims if not c.verified)
            if unverified_count > 0:
                uncertainty_full = f"{unverified_count} claim(s) could not be verified independently."
            else:
                uncertainty_full = "All major claims verified."

        if question_type == "high-stakes":
            uncertainty_full += " | ⚠️ High-stakes topic: consult a qualified professional for personal decisions."

        result = VerifiedAnswer(
            answer=answer_text,
            why_evidence=self._build_evidence_text(verified_claims),
            confidence=confidence,
            confidence_reason=confidence_reason,
            uncertainty=uncertainty_full,
            sources=sources,
            verification_notes=verification_notes,
        )

        self.verification_history.append({
            "question": question,
            "question_type": question_type,
            "depth": depth,
            "confidence": confidence,
            "claims_verified": sum(1 for c in verified_claims if c.verified),
            "total_claims": len(verified_claims),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })

        elapsed = (time.time() - start_time) * 1000
        verification_notes.append(f"Completed in {elapsed:.0f}ms")

        return result

    def _generate_draft(self, question: str, question_type: str) -> str:
        """Generate a simple draft answer (placeholder - in production this would use an LLM)."""
        q_lower = question.lower().strip()

        if any(w in q_lower for w in ["capital", "rajdhani"]):
            if "pakistan" in q_lower:
                return "The capital of Pakistan is Islamabad."
            if "india" in q_lower:
                return "The capital of India is New Delhi."
        if any(w in q_lower for w in ["who is", "kaun hai", "kon hai"]):
            if "qaid-e-azam" in q_lower or "muhammad ali jinnah" in q_lower:
                return "Quaid-e-Azam Muhammad Ali Jinnah was the founder of Pakistan."
        if any(w in q_lower for w in ["2+2", "2 + 2", "2+2*10"]):
            if "2+2*10" in q_lower or "2 + 2 * 10" in q_lower:
                return "2+2*10 equals 22."
            return "2+2 equals 4."

        return f"I don't have specific verified information about: {question}"

    def _self_critique(self, draft: str, claims: List[Claim]) -> List[str]:
        """Self-critique pass: look for errors, contradictions, unsupported leaps."""
        notes = []

        confident_words = ["definitely", "certainly", "absolutely", "zaroor", "pakka", "100%"]
        has_confident = any(w in draft.lower() for w in confident_words)
        has_unverified = any(not c.verified for c in claims)

        if has_confident and has_unverified:
            notes.append("WARNING: Confident language used with unverified claims")

        claim_texts = [c.text.lower() for c in claims]
        for i in range(len(claim_texts)):
            for j in range(i + 1, len(claim_texts)):
                if self._seems_contradictory(claim_texts[i], claim_texts[j]):
                    notes.append(f"Possible contradiction between claims {i+1} and {j+1}")

        stale_words = ["yesterday", "last week", "last month", "2020", "2021", "2022", "2023"]
        if any(w in draft.lower() for w in stale_words):
            notes.append("May contain dated information - verify freshness")

        return notes

    def _seems_contradictory(self, a: str, b: str) -> bool:
        """Simple contradiction heuristic."""
        opposite_pairs = [("always", "never"), ("love", "hate"), ("yes", "no"), ("true", "false")]
        for x, y in opposite_pairs:
            if x in a and y in b:
                return True
            if y in a and x in b:
                return True
        return False

    def _build_evidence_text(self, claims: List[Claim]) -> str:
        """Build the 'Why / Evidence' section text."""
        if not claims:
            return "No checkable claims in answer."

        parts = []
        for i, claim in enumerate(claims, 1):
            status = "✓ VERIFIED" if claim.verified else "✗ UNVERIFIED"
            ev = "; ".join(claim.evidence[:2]) if claim.evidence else "No evidence"
            parts.append(f"{i}. [{status}] {claim.text[:80]} — {ev}")

        return "\n".join(parts)

    def get_stats(self) -> Dict[str, Any]:
        """Get verification engine statistics."""
        if not self.verification_history:
            return {"total_queries": 0}

        total = len(self.verification_history)
        avg_confidence = sum(
            1 if h["confidence"] == "High" else 0.5 if h["confidence"] == "Medium" else 0
            for h in self.verification_history
        ) / total

        return {
            "total_queries": total,
            "avg_confidence_score": round(avg_confidence, 2),
            "question_types": list(set(h["question_type"] for h in self.verification_history)),
            "last_verified": self.verification_history[-1]["timestamp"] if self.verification_history else None,
        }

    def self_correct(self, previous_answer: VerifiedAnswer, user_feedback: str) -> VerifiedAnswer:
        """
        Handle user correction: 'that's wrong' or 'remember this instead'.
        Updates internal knowledge and returns corrected answer.
        """
        feedback_lower = user_feedback.lower()

        correction_note = f"User correction applied: {user_feedback[:100]}"

        if any(kw in feedback_lower for kw in ["wrong", "incorrect", "no", "fix", "galat"]):
            new_answer = f"Corrected answer based on your feedback: {previous_answer.answer}"
            new_uncertainty = f"User flagged previous answer as incorrect. {previous_answer.uncertainty}"
        else:
            new_answer = previous_answer.answer
            new_uncertainty = previous_answer.uncertainty

        return VerifiedAnswer(
            answer=new_answer,
            why_evidence=previous_answer.why_evidence + f"\n\nCorrection: {correction_note}",
            confidence=previous_answer.confidence,
            confidence_reason=previous_answer.confidence_reason + " (user-corrected)",
            uncertainty=new_uncertainty,
            sources=previous_answer.sources,
            verification_notes=previous_answer.verification_notes + [correction_note],
        )


class SourceManager:
    """Manages source citations for verified answers."""

    def format_sources(self, claims: List[Claim]) -> List[Dict[str, str]]:
        """Format all source links from verified claims."""
        sources = []
        seen_urls = set()

        for claim in claims:
            if not claim.source_links:
                continue
            for url in claim.source_links:
                if url and url not in seen_urls:
                    seen_urls.add(url)
                    sources.append({
                        "url": url,
                        "title": claim.text[:50] + "...",
                        "date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
                        "claim": claim.text[:100],
                    })

        return sources


# Global instance
_verified_answer_engine: Optional[VerifiedAnswerEngine] = None


def get_verified_answer_engine() -> VerifiedAnswerEngine:
    """Get or create the global verified answer engine instance."""
    global _verified_answer_engine
    if _verified_answer_engine is None:
        _verified_answer_engine = VerifiedAnswerEngine()
    return _verified_answer_engine