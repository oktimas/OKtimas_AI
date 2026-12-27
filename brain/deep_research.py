"""gpt-researcher pattern — deep research pipeline for OKTIMAS.

Feature Source: assafelovic/gpt-researcher (MIT). Architecture adopted:
    planner (query generation) → execution agents (per-question search)
    → publisher (aggregated, source-tracked report).

OKTIMAS fit:
- Research team/skills already in ``brain.skill_packs.research_pack``;
  this module adds the missing PIPELINE: generated questions, per-source
  summaries, source-count + coverage stats, final publisher report.
- Retrieval via existing tools (search_google, wikipedia, academic);
  LLM via house facade — zero new dependencies.

Commands (via handle_research_pipeline, `deepresearch ...`):
    deepresearch plan <topic>              — planner: questions banao
    deepresearch gather <topic>            — per-question source summaries
    deepresearch report <topic>            — publisher: final report
    deepresearch status                    — last pipeline stats
"""

from __future__ import annotations

import json
import os
import re
from datetime import datetime

STATE_FILE = os.path.join(os.path.dirname(__file__), "deepresearch_state.json")
MIN_SOURCES = 3
_MAX_QUESTIONS = 6


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _load() -> dict:
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        if not isinstance(s, dict):
            raise ValueError
        s.setdefault("runs", [])
        return s
    except Exception:
        return {"runs": []}


def _save(s: dict) -> None:
    d = os.path.dirname(STATE_FILE)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------
# 1. PLANNER — research questions generate karo
# ---------------------------------------------------------------
def generate_questions(topic: str, count: int = 4) -> str:
    """Planner agent — objective research questions (LLM + fallback)."""
    topic = str(topic or "").strip()
    if len(topic) < 3:
        return "❌ Topic do — 'deepresearch plan why is Nvidia stock rising'"
    count = max(2, min(int(count), _MAX_QUESTIONS))
    questions = _llm_questions(topic, count)
    if not questions:   # deterministic fallback — template questions
        questions = [
            f"What is the current state of {topic}?",
            f"What are the main drivers behind {topic}?",
            f"What are the risks and criticisms of {topic}?",
            f"What do recent sources say about {topic}?",
        ][:count]
    s = _load()
    s["runs"].append({"t": _now(), "topic": topic,
                      "stage": "planned", "questions": questions})
    s["runs"] = s["runs"][-20:]
    _save(s)
    lines = [f"📋 PLANNER — {count} questions for '{topic}':"]
    for i, q in enumerate(questions, 1):
        lines.append(f"  {i}. {q}")
    lines.append("   Gather: deepresearch gather " + topic)
    return "\n".join(lines)


def _llm_questions(topic: str, count: int):
    """LLM se questions; None on failure (deterministic fallback)."""
    try:
        from brain.universal_llm import universal_llm
    except Exception:
        return None
    prompt = (f"Generate {count} distinct research questions about "
              f"'{topic}' that together form an objective opinion. "
              f"Reply ONLY with a JSON array of strings.")
    try:
        raw = universal_llm.ask(prompt)
        match = re.search(r"\[[\s\S]*\]", str(raw or ""))
        if not match:
            return None
        arr = json.loads(match.group(0))
        questions = [str(q).strip()[:200] for q in arr
                     if str(q).strip()][:count]
        return questions or None
    except Exception:
        return None


# ---------------------------------------------------------------
# 2. EXECUTION — per-question source gathering + summaries
# ---------------------------------------------------------------
def gather(topic: str, k: int = 3) -> str:
    """Execution agents — har question par sources + summaries."""
    topic = str(topic or "").strip()
    if len(topic) < 3:
        return "❌ Topic do — 'deepresearch gather Nvidia stock'"
    s = _load()
    last_plan = next((r for r in reversed(s["runs"])
                      if r.get("topic") == topic and r.get("questions")),
                     None)
    questions = (last_plan or {}).get("questions") or [
        f"What is the current state of {topic}?",
        f"What are the main drivers behind {topic}?"]
    summaries = []
    all_sources = []
    for q in questions:
        sources, summary = _gather_question(q, k)
        all_sources.extend(sources)
        summaries.append({"question": q, "summary": summary,
                          "sources": sources})
    s["runs"].append({"t": _now(), "topic": topic, "stage": "gathered",
                      "summaries": summaries,
                      "source_count": len(all_sources)})
    s["runs"] = s["runs"][-20:]
    _save(s)
    lines = [f"🔎 EXECUTION — {len(questions)} questions, "
             f"{len(all_sources)} sources:"]
    for item in summaries:
        lines.append(f"  Q: {item['question'][:90]}")
        lines.append(f"     {item['summary'][:150]}")
        for src in item["sources"][:2]:
            lines.append(f"     • {src[:80]}")
    coverage = "✅ enough sources" if len(all_sources) >= MIN_SOURCES \
        else f"⚠️ only {len(all_sources)} sources (min {MIN_SOURCES})"
    lines.append(f"   Coverage: {coverage}")
    lines.append("   Report: deepresearch report " + topic)
    return "\n".join(lines)


def _gather_question(question: str, k: int):
    """Ek question ke sources (tools) + LLM summary."""
    sources, texts = [], []
    try:
        from brain.tool_registry import run_tool
        web = run_tool("search_google", query=question)
        if web and "❌" not in str(web):
            for url in re.findall(r"https?://[^\s)\]\"'>]+",
                                  str(web))[:k]:
                sources.append(url)
        try:
            wiki = run_tool("wikipedia", query=question[:150])
            if wiki and "❌" not in str(wiki):
                texts.append(str(wiki)[:600])
        except Exception:
            pass
    except Exception:
        pass
    if not sources and not texts:
        sources = [f"(no retrieval for: {question[:60]})"]
    summary = _llm_summary(question, texts) or \
        f"Aggregated {len(sources)} sources; verification pending."
    return sources, summary


def _llm_summary(question: str, texts):
    try:
        from brain.universal_llm import universal_llm
    except Exception:
        return None
    joined = "\n".join(t for t in texts) or "(web sources only)"
    prompt = (f"Question: {question}\nSources:\n{joined[:2000]}\n"
              f"Summarize findings in <=120 words, cite source positions.")
    try:
        return str(universal_llm.ask(prompt) or "").strip()[:600] or None
    except Exception:
        return None


# ---------------------------------------------------------------
# 3. PUBLISHER — final aggregated report
# ---------------------------------------------------------------
def publish(topic: str) -> str:
    """Publisher — saari summaries se final source-tracked report."""
    topic = str(topic or "").strip()
    if len(topic) < 3:
        return "❌ Topic do."
    s = _load()
    run = next((r for r in reversed(s["runs"])
                if r.get("topic") == topic and r.get("stage") == "gathered"),
               None)
    if run is None:
        return ("❌ Pehle gather karo — 'deepresearch gather " + topic + "'")
    summaries = run.get("summaries", [])
    src_count = run.get("source_count", 0)
    if src_count < MIN_SOURCES:
        return (f"⚠️ {src_count} sources hi mile (min {MIN_SOURCES}) — "
                "report biased ho sakti hai. Aur gather karo.")
    report = _llm_publish(topic, summaries) or _deterministic_publish(topic,
                                                                     summaries)
    s["runs"].append({"t": _now(), "topic": topic, "stage": "published",
                      "report_chars": len(report)})
    s["runs"] = s["runs"][-20:]
    _save(s)
    lines = [f"📜 RESEARCH REPORT — '{topic}'",
             f"   Sources: {src_count} | Questions: {len(summaries)}",
             "", report[:3000]]
    return "\n".join(lines)


def _llm_publish(topic: str, summaries):
    try:
        from brain.universal_llm import universal_llm
    except Exception:
        return None
    digest = "\n".join(
        f"Q: {s['question']}\nFindings: {s['summary'][:400]}"
        for s in summaries)
    prompt = (f"Topic: {topic}\nResearch findings:\n{digest[:4000]}\n"
              f"Write a structured research report (<=800 words): "
              f"summary, findings, risks, conclusion.")
    try:
        out = str(universal_llm.ask(prompt) or "").strip()
        return out or None
    except Exception:
        return None


def _deterministic_publish(topic: str, summaries) -> str:
    """No-LLM fallback — findings ko sections mein jor dete hain."""
    lines = [f"Research Report: {topic}", "",
             "SUMMARY", f"{len(summaries)} questions investigated."]
    lines.append("")
    lines.append("FINDINGS")
    for s in summaries:
        lines.append(f"- {s['question'][:80]}: {s['summary'][:200]}")
    lines.append("")
    lines.append("CONCLUSION")
    lines.append(f"Aggregated across {len(summaries)} questions. "
                 "Verify critical claims against cited sources.")
    return "\n".join(lines)


# ---------------------------------------------------------------
# STATUS + DISPATCHER
# ---------------------------------------------------------------
def status() -> str:
    s = _load()
    if not s["runs"]:
        return "Koi deepresearch run nahi — 'deepresearch plan <topic>'."
    last = s["runs"][-1]
    return (f"🔎 Last run [{last['t']}] {last['stage']}: "
            f"'{last.get('topic', '?')[:60]}' "
            f"({last.get('source_count', '?')} sources)")


def handle_research_pipeline(text: str, raw: str = ""):
    """`deepresearch ...` dispatcher — None if not matching."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0] != "deepresearch":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2] if len(parts) > 2 else ""
    if sub == "plan":
        return generate_questions(rest)
    if sub == "gather":
        return gather(rest)
    if sub == "report":
        return publish(rest)
    if sub == "status":
        return status()
    return ("❌ deepresearch commands: plan | gather | report | status")
