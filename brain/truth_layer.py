"""Truth Layer — hallucination detection & fact verification for OKTIMAS.

Feature sources adopted (patterns, house impl — no viral dependencies):
    - EdinburghNLP/awesome-hallucination-detection (list — taxonomy)
    - zjunlp/EasyDetect, taka4rest/CriticChain (claim-level detect)
    - confident-ai/deepeval (G-Eval style scoring, metrics)
    - Libr-AI/OpenFactVerification, yuxiaw/OpenFactCheck (fact pipeline)
    - vectara/hallucination-leaderboard (hallucination rate benchmark)
    - Skillproofdev/research-discipline (source discipline rules)

Core pipeline:
    extract claims → classify (fact/opinion/speculation) →
    verify each (LLM + heuristics) → truth score + verdict

Commands (via handle_truth_command, `truth ...`):
    truth check <text>               — full pipeline + score
    truth claims <text>              — sirf claims + types
    truth score <text>               — sirf numeric verdict
    truth rate <text>                — hallucination rate (vectara style)
"""

from __future__ import annotations

import json
import os
import re

STATE_FILE = os.path.join(os.path.dirname(__file__), "truth_state.json")

CLAIM_SPLIT_RE = re.compile(r"(?<![A-Z])\.\s+|\!\s+|\?\s+|\n+")
NUM_RE = re.compile(r"\b\d[\d,.]*\b|%|\$")
HEDGE_RE = re.compile(
    r"\b(maybe|might|could|possibly|perhaps|likely|suggests?|appears?|"
    r"reportedly|allegedly|estimates?|approx)\b", re.I)
FACT_VERB_RE = re.compile(
    r"\b(is|are|was|were|has|have|had|will|launched|announced|reported|"
    r"costs?|earned|grew|fell|rose)\b", re.I)
ABSOLUTE_RE = re.compile(
    r"\b(always|never|all|none|every|everyone|no one|definitely|"
    r"certainly|guaranteed)\b", re.I)


def _now() -> str:
    import time
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _load() -> dict:
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        return s if isinstance(s, dict) else {"checks": []}
    except Exception:
        return {"checks": []}


def _save(s: dict) -> None:
    d = os.path.dirname(STATE_FILE)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------
# 1. CLAIM EXTRACTION + CLASSIFICATION
# ---------------------------------------------------------------
def extract_claims(text: str):
    """Sentences → claim dicts with type classification."""
    text = str(text or "").strip()
    if len(text) < 10:
        return []
    claims = []
    for raw in CLAIM_SPLIT_RE.split(text):
        claim = raw.strip()
        if len(claim) < 12:
            continue
        claims.append({
            "text": claim[:300],
            "type": _classify(claim),
            "has_numbers": bool(NUM_RE.search(claim)),
            "hedged": bool(HEDGE_RE.search(claim)),
            "absolute": bool(ABSOLUTE_RE.search(claim)),
        })
        if len(claims) >= 20:
            break
    return claims


def _classify(claim: str) -> str:
    """fact | opinion | speculation — heuristic classifier."""
    if ABSOLUTE_RE.search(claim):
        return "speculation"     # absolute language = risky claim
    if HEDGE_RE.search(claim):
        return "speculation"
    if FACT_VERB_RE.search(claim):
        return "fact"            # verifiable assertion
    return "opinion"


# ---------------------------------------------------------------
# 2. VERIFICATION — per claim
# ---------------------------------------------------------------
def verify_claim(claim: dict) -> dict:
    """Ek claim ki verification — risk score 0..1 (1 = high risk).

    Heuristics pehle (deterministic), LLM availability par refine.
    """
    risk = 0.0
    ctype = claim["type"]
    if ctype == "fact":
        risk += 0.15             # verifiable — baseline risk
        if claim["has_numbers"]:
            risk += 0.10         # numbers need source check
    elif ctype == "speculation":
        risk += 0.45             # hedged/absolute — unverified
    else:                        # opinion
        risk += 0.25
    if claim["absolute"]:
        risk += 0.20
    risk = min(risk, 1.0)

    # LLM refinement (agar available) — source-backed check
    llm_verdict = _llm_verify(claim["text"])
    verdict = "unverified"
    if llm_verdict:
        verdict = llm_verdict    # supported | contradicted | unverifiable
        if verdict == "supported":
            risk = max(0.0, risk - 0.3)
        elif verdict == "contradicted":
            risk = min(1.0, risk + 0.4)
    return {**claim, "risk": round(risk, 2), "verdict": verdict}


def _llm_verify(claim_text: str):
    """LLM se claim verification; None on failure."""
    try:
        from brain.universal_llm import universal_llm
    except Exception:
        return None
    prompt = (f"Verify this claim against your knowledge. Reply ONLY one "
              f"word: supported, contradicted, or unverifiable.\n"
              f"Claim: {claim_text[:400]}")
    try:
        reply = str(universal_llm.ask(prompt) or "").strip().casefold()
        for word in ("supported", "contradicted", "unverifiable"):
            if word in reply:
                return word
    except Exception:
        pass
    return None


# ---------------------------------------------------------------
# 3. SCORES — truth score + hallucination rate
# ---------------------------------------------------------------
def truth_score(text: str) -> dict:
    """Full pipeline — returns metrics dict."""
    claims = [verify_claim(c) for c in extract_claims(text)]
    if not claims:
        return {"claims": 0, "truth_score": None, "hallucination_rate": None,
                "verdict": "no verifiable claims"}
    total_risk = sum(c["risk"] for c in claims)
    truth = round(1.0 - total_risk / len(claims), 2)
    hallucinated = sum(1 for c in claims
                       if c["verdict"] == "contradicted"
                       or (c["verdict"] == "unverified" and c["risk"] >= 0.6))
    rate = round(hallucinated / len(claims), 2)
    if truth >= 0.75:
        verdict = "✅ TRUSTWORTHY"
    elif truth >= 0.5:
        verdict = "⚠️ VERIFY SOURCES"
    else:
        verdict = "❌ HIGH RISK — likely hallucinations"
    return {"claims": len(claims), "truth_score": truth,
            "hallucination_rate": rate, "verdict": verdict,
            "detail": claims}


def check(text: str) -> str:
    """Human-facing full report."""
    text = str(text or "").strip()
    if len(text) < 10:
        return "❌ Text do (min 10 chars) — 'truth check <paragraph>'"
    m = truth_score(text)
    if m["claims"] == 0:
        return "❌ Koi verifiable claim nahi mila."
    s = _load()
    s.setdefault("checks", []).append({
        "t": _now(), "claims": m["claims"],
        "truth_score": m["truth_score"],
        "hallucination_rate": m["hallucination_rate"]})
    s["checks"] = s["checks"][-20:]
    _save(s)
    lines = [f"🔬 TRUTH REPORT — {m['verdict']}",
             f"   Claims: {m['claims']} | Truth score: {m['truth_score']} "
             f"| Hallucination rate: {m['hallucination_rate']}"]
    risky = sorted(m["detail"], key=lambda c: -c["risk"])[:3]
    if risky:
        lines.append("   Top risk claims:")
        for c in risky:
            lines.append(f"   ⚠️ [{c['type']} {c['risk']}] "
                         f"{c['text'][:90]}")
    return "\n".join(lines)


def rate(text: str) -> str:
    """vectara-style hallucination rate only."""
    m = truth_score(text)
    if m["claims"] == 0:
        return "❌ Koi claim nahi."
    return (f"📉 Hallucination rate: {m['hallucination_rate']} "
            f"({m['claims']} claims) — {m['verdict']}")


# ---------------------------------------------------------------
# DISPATCHER
# ---------------------------------------------------------------
def handle_truth_command(text: str, raw: str = ""):
    """`truth ...` dispatcher — None if not matching."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=1)
    if not parts or parts[0] != "truth":
        return None
    rest = parts[1] if len(parts) > 1 else ""
    sub, _, body = rest.partition(" ")
    sub = sub.casefold()
    body = body.strip() or rest.strip()
    if sub == "check":
        return check(body)
    if sub == "claims":
        claims = extract_claims(body)
        if not claims:
            return "❌ Koi claim nahi mila."
        lines = [f"🔬 {len(claims)} claims:"]
        for i, c in enumerate(claims, 1):
            lines.append(f"  {i}. [{c['type']}] {c['text'][:90]}")
        return "\n".join(lines)
    if sub == "score":
        m = truth_score(body)
        if m["claims"] == 0:
            return "❌ Koi claim nahi."
        return f"🎯 Truth score: {m['truth_score']} ({m['verdict']})"
    if sub == "rate":
        return rate(body)
    return ("❌ truth commands: check <text> | claims <text> | "
            "score <text> | rate <text>")
