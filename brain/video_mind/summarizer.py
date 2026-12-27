"""Stage 8: extractive summarization (frequency-ranked sentences, no model)."""

from __future__ import annotations

import re
from typing import Any, Dict, List

_STOP = {
    "the", "a", "an", "and", "or", "but", "if", "then", "than", "that", "this",
    "these", "those", "is", "are", "was", "were", "be", "been", "being", "to",
    "of", "in", "on", "for", "with", "at", "by", "from", "as", "it", "its",
    "we", "you", "they", "he", "she", "i", "not", "no", "do", "does", "did",
    "so", "such", "can", "will", "would", "should", "could", "have", "has", "had",
}


def _sentences(text: str) -> List[str]:
    parts = re.split(r"(?<=[.!?])\s+|\n+", str(text or ""))
    return [p.strip() for p in parts if len(p.strip()) > 20]


def summarize(text: str, max_sentences: int = 5) -> Dict[str, Any]:
    """Return the highest-scoring sentences in original order."""
    try:
        max_sentences = max(1, min(20, int(max_sentences)))
    except (TypeError, ValueError):
        max_sentences = 5
    sents = _sentences(text)
    if not sents:
        return {"ok": False, "summary": "", "sentences": 0, "note": "no usable text"}

    freq: Dict[str, int] = {}
    for s in sents:
        for w in re.findall(r"[a-z0-9]+", s.lower()):
            if w in _STOP or len(w) < 3:
                continue
            freq[w] = freq.get(w, 0) + 1

    scored = []
    for i, s in enumerate(sents):
        words = [w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in _STOP]
        if not words:
            continue
        score = sum(freq.get(w, 0) for w in words) / (len(words) ** 0.5)
        scored.append((score, i, s))

    top = sorted(scored, reverse=True)[:max_sentences]
    top.sort(key=lambda x: x[1])
    summary = " ".join(s for _, _, s in top)
    return {
        "ok": True,
        "summary": summary,
        "sentences": len(top),
        "total_sentences": len(sents),
        "compression": round(len(summary) / max(1, len(text)), 3),
    }
