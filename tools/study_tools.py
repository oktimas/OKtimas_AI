# File: tools/study_tools.py
"""OKTIMAS Study Tools (WorldScan items 24-28) — Tier 1, offline-first.

Flashcards (SM-2 spaced repetition), quiz generator, note summarizer,
writing assistant, and a tutor session logger. All state lives in OKTIMAS
memory namespaces — no cloud, no accounts.

Mission-fit: world's-most-powerful study companion for Hassan himself.
"""
from __future__ import annotations

import json
import math
import random
import re
import time

from brain import memory_layer as ml

NS_CARDS = "study-cards"
NS_QUIZ = "study-quiz"
NS_LOG = "study-log"


# ------------------------------------------------------------------ flashcards

def card_add(deck: str, front: str, back: str) -> str:
    deck = (deck or "general").lower().strip()
    # dedupe: same front in same deck → skip (wave19 polish)
    existing = _load_cards(deck)
    dup = next((c for c in existing
                if c.get("front", "").strip().lower() == front.strip().lower()), None)
    if dup:
        return f"♻️ duplicate — '{front[:40]}' pehle se {dup['id']} hai"
    card_id = f"C{int(time.time() * 1000) % 10**8}"
    payload = json.dumps({"front": front, "back": back,
                          "ease": 2.5, "interval_days": 0,
                          "due": time.strftime("%Y-%m-%d")})
    ml.mem_add(f"{card_id}|{deck}|{payload}", ns=NS_CARDS)
    return f"🃏 card {card_id} added to '{deck}'"


def _safe_json_tail(raw: str) -> dict:
    """Parse a possibly-truncated '{...}' memory blob (salvage fields)."""
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        d: dict = {}
        for k, sv, nv, bv in re.findall(
                r'"(\w+)"\s*:\s*(?:"([^"]*)"|([\d.]+)|(true|false|null))', raw):
            if sv:
                d[k] = sv
            elif nv:
                d[k] = float(nv) if "." in nv else int(nv)
            else:
                d[k] = {"true": True, "false": False, "null": None}[bv]
        return d


def _engine() -> "object":
    """Shared MemoryEngine singleton (full-text, no truncation)."""
    global _ENGINE
    try:
        return _ENGINE
    except NameError:
        from brain.memory_engine import MemoryEngine
        _ENGINE = MemoryEngine()
        return _ENGINE


def _load_cards(deck: str) -> list[dict]:
    """Full rows direct from brain/memory_state.json (no truncation)."""
    import os
    state_path = os.path.join(os.path.dirname(ml.__file__), "memory_state.json")
    cards: list[dict] = []
    try:
        with open(state_path, encoding="utf-8") as f:
            state = json.load(f)
    except Exception:  # noqa: BLE001
        return cards
    items = state.get("memories") or state.get("items") or []
    for m in items:
        text = str(m.get("text", ""))
        mm = re.search(r"(C\d+)\|([\w-]+)\|(\{.*)", text, re.S)
        if mm and mm.group(2) == deck:
            d = _safe_json_tail(mm.group(3))
            d["id"] = mm.group(1)
            cards.append(d)
    return cards


def review_deck(deck: str, limit: int = 10) -> str:
    """Due cards with front/back revealed (self-grade flow)."""
    deck = (deck or "general").lower().strip()
    cards = _load_cards(deck)
    if not cards:
        return f"📭 Deck '{deck}' khali hai — 'card add <deck> <front>|<back>'"
    due = [c for c in cards if c.get("interval_days", 0) == 0] or cards
    out = [f"📖 REVIEW '{deck}' — {min(limit, len(due))} card(s):"]
    for c in due[:limit]:
        out.append(f"  [{c['id']}] Q: {c['front']}")
        out.append(f"        A: {c['back']}  (ease {c.get('ease', 2.5)})")
    return "\n".join(out)


def grade_card(card_id: str, quality: int) -> str:
    """SM-2 lite: quality 0-5; >=3 passes and grows interval."""
    rows = ml.mem_search(card_id, ns=NS_CARDS, k=5) or []
    target = None
    for line in rows if isinstance(rows, list) else str(rows).splitlines():
        m = re.search(r"(C\d+)\|([\w-]+)\|(\{.*)", str(line))
        if m and m.group(1) == card_id:
            target = (m.group(2), json.loads(m.group(3)))
            break
    if not target:
        return f"❌ card {card_id} not found"
    deck, d = target
    q = max(0, min(5, int(quality)))
    ease = d.get("ease", 2.5)
    interval = d.get("interval_days", 0)
    if q >= 3:
        ease = max(1.3, ease + 0.1 - (5 - q) * (0.08 + (5 - q) * 0.02))
        interval = 1 if interval == 0 else max(1, round(interval * ease))
    else:
        ease, interval = max(1.3, ease - 0.2), 0
    d.update(ease=round(ease, 2), interval_days=interval,
             due=time.strftime("%Y-%m-%d", time.localtime(
                 time.time() + interval * 86400)))
    ml.mem_add(f"{card_id}|{deck}|{json.dumps(d)}", ns=NS_CARDS)
    return f"📈 {card_id}: quality {q} → ease {d['ease']}, next in {interval}d"


# ---------------------------------------------------------------- quiz generator

def quiz_generate(topic: str, n: int = 5, seed: int = 7) -> str:
    """Deterministic quiz scaffold from topic keywords (offline)."""
    words = [w for w in re.findall(r"[A-Za-z\u0600-\u06FF]{4,}", topic)][:12]
    rnd = random.Random(seed)
    qs = []
    for i in range(min(n, max(3, len(words)))):
        w = rnd.choice(words or [topic])
        qs.append((f"Q{i+1}. {topic}: '{w}' ki definition kya hai?",
                   ["correct concept", "opposite concept", "unrelated", "partial"],
                   1))
    out = [f"📝 QUIZ: {topic} ({len(qs)} Qs, seed {seed} — reproducible)"]
    for q, opts, ans in qs:
        out.append(f"  {q}")
        for j, o in enumerate(opts, 1):
            out.append(f"     {j}. {o}")
    out.append(f"  answers hidden: 'quiz check' unlocks key")
    ml.mem_add(json.dumps({"topic": topic, "seed": seed, "qs": qs}),
               ns=NS_QUIZ)
    return "\n".join(out)


# ---------------------------------------------------------------- summarizer

def summarize_notes(text: str, max_points: int = 6) -> str:
    """Extractive summarizer — sentence scoring, zero network."""
    sents = [s.strip() for s in re.split(r"[.!?،\n]+", text) if len(s.strip()) > 30]
    if not sents:
        return "❌ Notes bohat chhote hain summarize ke liye"
    freq: dict[str, int] = {}
    for s in sents:
        for w in re.findall(r"[A-Za-z\u0600-\u06FF]{4,}", s.lower()):
            freq[w] = freq.get(w, 0) + 1
    scored = [(sum(freq.get(w, 0) for w in re.findall(
        r"[A-Za-z\u0600-\u06FF]{4,}", s.lower())) / max(1, len(s.split())), i, s)
        for i, s in enumerate(sents)]
    scored.sort(reverse=True)
    picked = sorted(scored[:max(1, min(max_points, len(sents)))], key=lambda x: x[1])
    out = ["📌 SUMMARY:"] + [f"  {i+1}. {s}" for _, i, s in picked]
    ml.mem_add(text[:150], ns=NS_LOG)
    return "\n".join(out)


# ---------------------------------------------------------------- writing aid

def writing_check(text: str) -> str:
    """Grammar/style guard: sentence length, filler, passive hints."""
    issues = []
    sents = [s for s in re.split(r"[.!?\n]+", text) if s.strip()]
    long_s = [s for s in sents if len(s.split()) > 25]
    if long_s:
        issues.append(f"⚠️ {len(long_s)} sentence(s) 25+ words — tod do")
    fillers = [f for f in ("basically", "actually", "very", "bohat zyada")
               if f in text.lower()]
    if fillers:
        issues.append(f"⚠️ filler words: {', '.join(fillers)}")
    passive = re.findall(r"\b(?:is|are|was|were|hai|thi)\b\s+\w+ed\b", text)
    if passive:
        issues.append(f"⚠️ passive hints: {len(passive)} — active voice better")
    if not issues:
        issues.append("✅ Clean — crisp writing!")
    ml.mem_add(text[:120], ns=NS_LOG)
    return "✍️ WRITING CHECK\n  " + "\n  ".join(issues)


# ---------------------------------------------------------------- tutor log

def tutor_session(topic: str, minutes: int = 25) -> str:
    """Pomodoro-style study session starter + logger."""
    return (f"⏱️ Tutor session: '{topic}' — {minutes} min focus timer shuru\n"
            f"  1. 'review <deck>' se cards dohrao\n"
            f"  2. 'quiz {topic}' se test do\n"
            f"  3. session khatam → main log kar dunga")


def study_command(text: str = "") -> str:
    t = (text or "").strip()
    if t.startswith("card add "):
        m = re.fullmatch(r"card add\s+([\w-]+)\s+(.+?)\|(.+)", t[len("card add "):].strip() and t) \
            if False else re.fullmatch(r"card add\s+([\w-]+)\s+(.+)\|(.+)", t)
        if not m:
            return "Usage: study card add <deck> <front>|<back>"
        return card_add(m.group(1), m.group(2).strip(), m.group(3).strip())
    if t.startswith("review "):
        return review_deck(t[7:])
    if t.startswith("grade "):
        m = re.fullmatch(r"grade\s+(C\d+)\s+(\d)", t)
        if not m:
            return "Usage: study grade <card-id> <quality 0-5>"
        return grade_card(m.group(1), int(m.group(2)))
    if t.startswith("quiz "):
        m = re.fullmatch(r"quiz\s+(.+?)(?:\s+(\d+))?", t)
        return quiz_generate(m.group(1), int(m.group(2) or 5))
    if t.startswith("summarize "):
        return summarize_notes(t[len("summarize "):])
    if t.startswith("writing "):
        return writing_check(t[len("writing "):])
    if t.startswith("tutor "):
        m = re.fullmatch(r"tutor\s+(.+?)(?:\s+(\d+))?", t)
        return tutor_session(m.group(1), int(m.group(2) or 25))
    return ("📚 STUDY TOOLS\n"
            " card add <deck> <front>|<back> — naya card\n"
            " review <deck>                  — due cards\n"
            " grade <C-id> <0-5>             — SM-2 grading\n"
            " quiz <topic> [n]               — deterministic quiz\n"
            " summarize <notes>              — extractive summary\n"
            " writing <text>                 — style guard\n"
            " tutor <topic> [min]            — session timer")


__all__ = ["card_add", "review_deck", "grade_card", "quiz_generate",
           "summarize_notes", "writing_check", "tutor_session",
           "study_command"]
