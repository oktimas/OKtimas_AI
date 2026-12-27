"""OKtIMAS FileMind Analysis Module

Core analysis functions for file content.
"""
from __future__ import annotations
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
from datetime import datetime
from .inventory import FileInfo, FileResult, FileType, PermissionState


class AnalysisResult:
    """Result of file analysis."""
    def __init__(self):
        self.summary: str = ""
        self.key_points: List[str] = []
        self.entities: Dict[str, List[str]] = {"people": [], "organizations": [], "dates": []}
        self.sentiment: str = "neutral"
        self.confidence: float = 0.8
        self.errors: List[str] = []


class FileAnalyzer:
    """Analyzes file content for insights and patterns."""
    
    def analyze_text(self, content: str, file_type: str = "text") -> AnalysisResult:
        """Analyze text content and extract insights."""
        result = AnalysisResult()
        
        if not content or not content.strip():
            return result
        
        # Basic analysis
        lines = content.split("\n")
        non_empty_lines = [l for l in content.split("\n") if l.strip()]
        
        # Basic entity extraction (simple patterns)
        import re
        
        # Find dates
        date_pattern = r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b"
        dates = re.findall(date_pattern, content)
        if dates:
            result.entities["dates"] = list(set(dates))
        
        # Find potential names (capitalized words - simplified)
        caps_words = re.findall(r"\b[A-Z][a-z]{2,}\b", content)
        if caps_words:
            # Filter out common words
            common = {"The", "This", "That", "With", "Have", "From"}
            unique_caps = [w for w in caps_words if w not in common]
            result.entities["people"] = list(set(unique_caps))[:10]
        
        # Find organizations (longer capitalized phrases)
        org_pattern = r"[A-Z][A-Za-z\s]{3,20}"
        orgs = re.findall(org_pattern, content)
        result.entities["organizations"] = list(set(orgs))[:10]
        
        # Basic summary
        if content.strip():
            first_sentence = content.split(". ")[0][:100]
            result.summary = f"Content about: {first_sentence}"
        
        # Key points (first sentence of each paragraph)
        paragraphs = content.split("\n\n")
        for para in paragraphs:
            if para.strip():
                first_sentence = para.strip().split(". ")[0][:80]
                result.key_points.append(f"• {first_sentence}")
        
        # Limit key points
        result.key_points = result.key_points[:5]
        
        return result
    
    @staticmethod
    def read_text(path: str, limit_bytes: int = 200_000) -> str:
        """Read file content as text (read-only, original untouched)."""
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                return fh.read(limit_bytes)
        except (OSError, PermissionError) as exc:
            return ""


# ======================================================================
# PUBLIC FUNCTIONS (brain/filemind/__init__.py exports)
# ======================================================================

def analyze_file(path: str) -> AnalysisResult:
    """Analyze a text-readable file on disk — returns AnalysisResult
    (summary, key_points, entities, ...). Permission-safe: read-only."""
    import os  # local import — file-path helpers for this wrapper
    analyzer = FileAnalyzer()
    content = analyzer.read_text(path)
    if not content:
        result = AnalysisResult()
        result.errors.append(
            f"file read fail ya khali: {path}")
        return result
    ext = os.path.splitext(path)[1].lower().lstrip(".")
    file_type = "text" if ext else "text"
    return analyzer.analyze_text(content, file_type)


def extract_entities(content: str) -> Dict[str, List[str]]:
    """Extract entities (people / organizations / dates) from content."""
    return FileAnalyzer().analyze_text(content).entities