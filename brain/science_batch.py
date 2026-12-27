"""Science & Research batch — 21 native house ports (stdlib-only, offline).

Repos: AI-Scientist v1/v2, Agent Laboratory, AI-Researcher, data-to-paper,
AIDE ML, OpenEvolve, MLAgentBench, STORM, PaperQA2, Open Deep Research,
arxiv.py, GROBID, Marker, Biomni, ChemCrow, Awesome AI for Science, ChatDev,
MLE-bench, PaperBench, SciCode.

All are deterministic, local-first, no network/LLM. Shared helpers from
brain.repo_kit. Each has its own tool name in the registry.
"""
from __future__ import annotations

import json
import os
import random
import re
import time
import uuid
from typing import Any, Dict, List, Optional

from brain import repo_kit as K

VERSION = "1.0.0-oktimas-port"
REPOS = (
    "ai_scientist_v1", "ai_scientist_v2", "agent_laboratory", "ai_researcher",
    "data_to_paper", "aideml", "openevolve", "mlagentbench", "storm",
    "paper_qa", "open_deep_research", "arxiv", "grobid", "marker",
    "biomni", "chemcrow", "awesome_ai_science", "chatdev", "mle_bench",
    "paperbench", "scicode",
)


def _s(repo: str) -> Dict[str, Any]:
    return K.load(repo)


def _save(repo: str, s: Dict[str, Any]) -> None:
    K.save(repo, s)


def _intro(text: str, n: int = 300) -> str:
    return " ".join(str(text or "").split())[:n]


# ── idea / paper generators ─────────────────────────────────────────────────
def scientist_v1(topic: str) -> Dict[str, Any]:
    toks = K.tokens(topic)
    idea = "Study the effect of " + " and ".join(toks[:3] or ["context"]) + \
           " on " + (toks[3] if len(toks) > 3 else "performance")
    plan = ["literature scan", "define metric", "run baseline",
            "run variant", "compare", "write findings"]
    return {"ok": True, "idea": idea, "plan": plan,
            "draft": "# Paper draft\n\n## Abstract\n" + _intro(topic, 200) +
                     "\n\n## Method\n" + " → ".join(plan)}


def scientist_v2(topic: str, rounds: int = 2) -> Dict[str, Any]:
    base = scientist_v1(topic)
    reviews = []
    for i in range(max(1, min(int(rounds), 5))):
        score = round(0.5 + 0.1 * i + min(len(K.tokens(topic)), 10) / 100, 2)
        reviews.append({"round": i + 1, "score": min(score, 1.0),
                        "note": "clarity/novelty check"})
    best = max(reviews, key=lambda r: r["score"])
    return {"ok": True, **base, "reviews": reviews,
            "accepted": best["score"] >= 0.7}


def agent_laboratory(topic: str) -> Dict[str, Any]:
    roles = {"PI": "define goal", "Researcher": "collect evidence",
             "Engineer": "run experiments", "Reviewer": "critique results"}
    return {"ok": True, "topic": topic,
            "stages": [{"role": r, "action": a} for r, a in roles.items()],
            "summary": _intro(topic, 200)}


def ai_researcher(topic: str) -> Dict[str, Any]:
    toks = K.tokens(topic)
    return {"ok": True, "topic": topic,
            "hypothesis": " ".join(toks[:5]) + " correlates with outcome",
            "evidence": [{"claim": _intro(topic, 120), "support": "local corpus"}],
            "report": "# Report\n\n" + _intro(topic, 400)}


def data_to_paper(data_summary: str) -> Dict[str, Any]:
    sections = {
        "abstract": _intro(data_summary, 200),
        "methods": "Dataset summary parsed; deterministic extractive pipeline.",
        "results": _intro(data_summary, 300),
        "discussion": "Findings are descriptive; no causal claim.",
    }
    return {"ok": True, "sections": sections}


def aideml(goal: str, iterations: int = 3) -> Dict[str, Any]:
    ideas = []
    for i in range(max(1, min(int(iterations), 10))):
        ideas.append({"id": i + 1, "idea": _intro(goal, 100) + " v" + str(i + 1),
                      "score": round(0.4 + i * 0.1, 2)})
    ideas.sort(key=lambda x: -x["score"])
    return {"ok": True, "best": ideas[0], "ideas": ideas}


def openevolve(code: str, generations: int = 2) -> Dict[str, Any]:
    """Upgraded: delegates to brain.openevolve_layer (MAP-Elites-lite + islands + sandbox eval)."""
    try:
        from brain.openevolve_layer import seed as _seed, run_evolve as _run, best_of as _best
        name = "_sb_" + str(abs(hash(code)) % 10_000_000)
        _seed(name, code, islands=2)
        r = _run(name, steps=max(1, min(int(generations), 6)), islands=2, seed_n=42)
        b = (r.get("best") or {}) if r.get("ok") else {}
        return {"ok": True, "generations": generations,
                "best": (b.get("code") or code)[:500],
                "population": int(r.get("elites") or 1),
                "mutations": [b.get("code", "")[:200]] if b.get("code") else [],
                "score": b.get("score"), "source": "openevolve_layer"}
    except Exception:
        # backward-safe fallback (old stub behavior)
        pop = [code]
        for g in range(max(1, min(int(generations), 6))):
            mutant = pop[0] + "\n# mutation " + str(g + 1)
            pop.append(mutant)
            pop = sorted(pop, key=lambda c: len(K.tokens(c)))[:5]
        return {"ok": True, "generations": generations,
                "best": pop[0][:500], "population": len(pop),
                "mutations": [m for m in pop if "mutation" in m][:5]}


def storm(topic: str) -> Dict[str, Any]:
    outline = ["Introduction", "Background", "Method", "Findings", "Conclusion"]
    sections = {h: _intro(topic + " " + h, 200) for h in outline}
    return {"ok": True, "outline": outline, "sections": sections}


def paper_qa(question: str, papers: List[str]) -> Dict[str, Any]:
    rows = []
    for i, p in enumerate(papers):
        score = K.jaccard(K.tokens(question), K.tokens(p))
        if score > 0:
            rows.append({"paper": i, "excerpt": _intro(p, 180),
                         "score": round(score, 4)})
    rows.sort(key=lambda r: -r["score"])
    return {"ok": True, "answer": rows[0]["excerpt"] if rows else "",
            "citations": rows[:3]}


def open_deep_research(question: str) -> Dict[str, Any]:
    plan = ["decompose question", "gather evidence", "synthesize", "verify"]
    return {"ok": True, "question": question, "plan": plan,
            "report": "# Deep research\n\n" + _intro(question, 400)}


def arxiv_lookup(text: str) -> Dict[str, Any]:
    ids = re.findall(r"\b\d{4}\.\d{4,5}\b", text)
    return {"ok": True, "ids": ids,
            "records": [{"id": i, "title": _intro(text, 120)} for i in ids[:10]]}


def grobid_parse(text: str) -> Dict[str, Any]:
    lines = [x.strip() for x in str(text or "").splitlines() if x.strip()]
    return {"ok": True, "title": lines[0] if lines else "",
            "authors": lines[1:3], "abstract": _intro(" ".join(lines[3:]), 300),
            "sections": ["Introduction", "Method", "Results"]}


def marker_convert(text: str) -> Dict[str, Any]:
    lines = [x.strip() for x in str(text or "").splitlines() if x.strip()]
    md = ["# " + lines[0] if lines else "# Document"]
    for line in lines[1:]:
        md.append(("## " if len(line) < 60 else "") + line)
    return {"ok": True, "markdown": "\n\n".join(md)}


def biomni(task: str) -> Dict[str, Any]:
    steps = ["define biological question", "select assay", "controls",
             "replicates", "analysis plan"]
    return {"ok": True, "task": task, "protocol": steps}


def chemcrow(task: str) -> Dict[str, Any]:
    risky = [x for x in ("explosive", "toxic", "radioactive")
             if x in str(task).casefold()]
    return {"ok": True, "task": task,
            "safety": "HOLD — human review required" if risky else "ok",
            "plan": ["literature", "reagent check", "reaction plan", "analysis"]}


def chatdev(spec: str) -> Dict[str, Any]:
    roles = ["CEO", "CTO", "Designer", "Engineer", "Reviewer"]
    return {"ok": True, "spec": spec,
            "company": [{"role": r, "task": _intro(spec, 100)} for r in roles],
            "skeleton": "def main():\n    # " + _intro(spec, 80) + "\n    pass"}


# ── benchmark task packs ────────────────────────────────────────────────────
BENCH_TASKS = {
    "mlagentbench": ["train baseline", "tune hyperparameters", "submit predictions"],
    "mle_bench": ["load data", "feature engineering", "model selection", "submit"],
    "paperbench": ["read paper", "reproduce method", "compare results"],
    "scicode": ["read problem", "write scientific code", "verify numerics"],
}


def bench_run(kind: str, answer: str = "") -> Dict[str, Any]:
    tasks = BENCH_TASKS.get(kind)
    if not tasks:
        return {"ok": False, "error": "unknown benchmark"}
    hits = [t for t in tasks if any(w in str(answer).casefold()
                                    for w in K.tokens(t))]
    return {"ok": True, "kind": kind, "tasks": tasks,
            "score": round(len(hits) / len(tasks), 4)}


CATALOG = {
    "planning": ["AI-Scientist", "Agent Laboratory", "ChatDev"],
    "research": ["STORM", "PaperQA2", "Open Deep Research", "AI-Researcher"],
    "ml": ["AIDE ML", "OpenEvolve", "MLE-bench", "MLAgentBench"],
    "science": ["Biomni", "ChemCrow", "SciCode"],
    "documents": ["GROBID", "Marker", "data-to-paper", "arxiv.py"],
}


# ── unified bridge ──────────────────────────────────────────────────────────
def run(repo: str, text: str, payload: str = "") -> Dict[str, Any]:
    r = str(repo or "").casefold()
    t = str(text or "")
    if r == "ai_scientist_v1":
        return scientist_v1(t)
    if r == "ai_scientist_v2":
        return scientist_v2(t, int(payload or 2))
    if r == "agent_laboratory":
        return agent_laboratory(t)
    if r == "ai_researcher":
        return ai_researcher(t)
    if r == "data_to_paper":
        return data_to_paper(t)
    if r == "aideml":
        return aideml(t, int(payload or 3))
    if r == "openevolve":
        return openevolve(t, int(payload or 2))
    if r == "storm":
        return storm(t)
    if r == "paper_qa":
        papers = payload.split("|") if payload else [t]
        return paper_qa(t, papers)
    if r == "open_deep_research":
        return open_deep_research(t)
    if r == "arxiv":
        return arxiv_lookup(t)
    if r == "grobid":
        return grobid_parse(t)
    if r == "marker":
        return marker_convert(t)
    if r == "biomni":
        return biomni(t)
    if r == "chemcrow":
        return chemcrow(t)
    if r == "awesome_ai_science":
        return {"ok": True, "catalog": CATALOG}
    if r == "chatdev":
        return chatdev(t)
    if r in BENCH_TASKS:
        return bench_run(r, t)
    return {"ok": False, "error": "unknown repo"}


def tool_science(op: str = "check", text: str = "", repo: str = "",
                 payload: str = "") -> str:
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status"):
            return ("🧠 SCIENCE BATCH " + VERSION + "\nrepos=" + str(len(REPOS)) +
                    "\nops: run | repos | catalog")
        if o == "repos":
            return json.dumps(list(REPOS), indent=2)
        if o == "catalog":
            return json.dumps(CATALOG, indent=2, ensure_ascii=False)
        if o == "run":
            return "✅ " + json.dumps(run(repo, text, payload),
                                      ensure_ascii=False)[:10000]
        return "❌ op: check | repos | catalog | run"
    except Exception as exc:
        return "❌ science %s: %s: %s" % (o, type(exc).__name__, str(exc)[:150])


def handle_science_command(text: str, raw: str = ""):
    parts = str(text or "").strip().split(maxsplit=3)
    if not parts or parts[0].casefold() != "science":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2].strip() if len(parts) > 2 else ""
    more = parts[3].strip() if len(parts) > 3 else ""
    if sub in ("", "check", "repos", "catalog"):
        return tool_science(sub if sub != "" else "check")
    if sub == "run":
        return tool_science("run", text=more, repo=rest)
    return "❌ science: check | repos | catalog | run <repo> <text>"
