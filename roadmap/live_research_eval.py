"""Live research evaluation through the real UniversalLLM adapter.

This module performs no network work at import time. Injection points (``ask``
or ``llm``) keep unit tests fully offline; the default path calls
``brain.universal_llm.UniversalLLM.ask(...)`` and therefore MAY contact live
providers. Provider identities and counts are recorded; secret values never
are.

Every prompt carries a run id so the universal LLM response cache cannot turn
a "live" benchmark run into cached answers from an earlier run.
"""
from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional, Sequence

from roadmap.research_eval import QUESTIONS, evaluate

_PROMPT = """Research benchmark {run_id}.
Question: {question}
Answer in one short factual sentence and give 1-3 authoritative source names or URLs.
Return ONLY compact JSON of the form {{"answer":"...","sources":["..."]}}.
Do not include markdown, commentary, or extra keys.
"""


def build_prompt(question: Dict[str, Any], run_id: str) -> str:
    """Return a fresh, cache-busting prompt for one benchmark question."""
    return _PROMPT.format(run_id=run_id, question=str(question.get("question", "")))


def extract_answer(result: Any) -> str:
    """Pull the answer text from common UniversalLLM response shapes."""
    if result is None:
        return ""
    if isinstance(result, dict):
        for key in ("answer", "response", "text", "content", "output", "result"):
            value = result.get(key)
            if isinstance(value, (str, int, float)) and str(value).strip():
                return str(value).strip()
        if result:
            return json.dumps(result, ensure_ascii=False, sort_keys=True)
        return ""
    if isinstance(result, (list, tuple)):
        return " ".join(str(item) for item in result if item).strip()
    return str(result).strip()


def extract_sources(result: Any) -> List[str]:
    """Pull source strings from JSON responses or plain-text Source: lines."""
    if result is None:
        return []
    candidates: List[Any] = []
    if isinstance(result, dict):
        for key in ("sources", "source", "citations", "references"):
            value = result.get(key)
            if value:
                candidates = value if isinstance(value, (list, tuple)) else [value]
                break
    elif isinstance(result, (list, tuple)):
        candidates = list(result)
    else:
        text = str(result)
        for line in text.splitlines():
            stripped = line.strip()
            if stripped.lower().startswith(("source:", "sources:")):
                candidates.append(stripped.split(":", 1)[-1].strip())
            elif "http://" in stripped or "https://" in stripped:
                candidates.append(stripped)

    sources: List[str] = []
    for item in candidates:
        if isinstance(item, dict):
            value = (item.get("url") or item.get("title")
                     or item.get("name") or item.get("snippet") or "")
        else:
            value = item
        text = str(value).strip() if value is not None else ""
        if text and text not in sources:
            sources.append(text[:300])
    return sources[:10]


def _provider_health(llm: Any) -> Dict[str, Any]:
    """Return non-secret provider counters from the live LLM health ledger."""
    if llm is None:
        return {}
    health = getattr(llm, "_health", None)
    if not isinstance(health, dict):
        return {}
    out: Dict[str, Any] = {}
    for provider, item in sorted(health.items()):
        if not isinstance(item, dict):
            continue
        out[str(provider)] = {
            "success": item.get("success", 0),
            "fail": item.get("fail", 0),
            "score": item.get("score", 1.0),
        }
    return out


def run(
    llm: Any = None,
    questions: Optional[Sequence[Dict[str, Any]]] = None,
    run_id: Optional[str] = None,
    ask: Optional[Callable[[str, bool], Any]] = None,
) -> Dict[str, Any]:
    """Ask the real adapter all questions, then grade with the fixed rubric.

    ``ask`` and ``llm`` are injection points for offline tests. The default
    path is a real ``UniversalLLM.ask`` call for every question.
    """
    if ask is None:
        if llm is None:
            from brain.universal_llm import UniversalLLM
            llm = UniversalLLM()
        ask = llm.ask
    if not callable(ask):
        raise TypeError("ask must be callable")

    use_questions = list(questions if questions is not None else QUESTIONS)
    stamp = datetime.now(timezone.utc).isoformat()
    rid = str(run_id or datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"))

    answers: Dict[str, str] = {}
    sources: Dict[str, List[str]] = {}
    attempts: List[Dict[str, Any]] = []

    for question in use_questions:
        qid = str(question.get("id", ""))
        prompt = build_prompt(question, rid)
        started = time.perf_counter()
        error = None
        raw: Any = None
        try:
            raw = ask(prompt, True)
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"
        elapsed = round(time.perf_counter() - started, 3)
        answer = extract_answer(raw)
        srcs = extract_sources(raw)
        answers[qid] = answer
        sources[qid] = srcs
        attempts.append({
            "id": qid,
            "seconds": elapsed,
            "answered": bool(answer),
            "answer_chars": len(answer),
            "source_count": len(srcs),
            "error": error,
            "raw_preview": str(raw)[:400] if raw is not None else "",
        })

    result = evaluate(answers, sources)
    expected_ids = {str(q.get("id")) for q in use_questions}
    responded = sum(1 for row in attempts if row["answered"])
    result.update({
        "mode": "live_llm",
        "responder": "brain.universal_llm.UniversalLLM.ask(...)",
        "generated_at": stamp,
        "run_id": rid,
        "network_calls": True,
        "question_count": len(use_questions),
        "responded": responded,
        "complete": responded == len(use_questions) and expected_ids.issubset(answers),
        "secrets_in_artifact": False,
        "provider_disclosure": (
            "Live HTTPS calls may be made to configured providers. Only provider "
            "names, health counters, HTTP statuses and model names are recorded. "
            "No key or token value is written to this report."
        ),
        "provider_health": _provider_health(llm),
        "last_models": dict(getattr(llm, "_last_model", {})) if llm is not None else {},
        "attempts": attempts,
    })
    return result
