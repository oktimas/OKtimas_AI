"""Stage 9: check claims against collected evidence (deterministic)."""

from __future__ import annotations

import re
from typing import Any, Dict, List


def _tokens(text: str) -> set:
    return {t for t in re.findall(r"[a-z0-9]+", str(text).lower()) if len(t) > 2}


def verify(claims: List[str], evidence: str, threshold: float = 0.5) -> List[Dict[str, Any]]:
    """Mark each claim supported / unsupported by token overlap with the evidence.

    This is a screening signal, not proof: a claim is only marked supported when
    at least `threshold` of its content tokens appear in the evidence.
    """
    ev = _tokens(evidence or "")
    rows: List[Dict[str, Any]] = []
    for claim in claims or []:
        c = _tokens(claim)
        if not c:
            rows.append({"claim": claim, "supported": False, "overlap": 0.0,
                         "reason": "no meaningful tokens"})
            continue
        overlap = len(c & ev) / len(c)
        rows.append({
            "claim": claim,
            "supported": overlap >= float(threshold),
            "overlap": round(overlap, 3),
            "reason": "evidence overlap above threshold" if overlap >= float(threshold)
                      else "insufficient evidence overlap",
        })
    return rows
