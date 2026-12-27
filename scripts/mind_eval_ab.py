# -*- coding: utf-8 -*-
"""Mind A/B eval — plain LLM vs OKTIMAS MIND (blind judge). 2026-12-03

Hassan ke "Real Benchmarks" hukam par: dawa nahi, DATA. Same 4 tasks,
(A) baseline = ek seedha LLM call, (B) mind.think() structured pipeline
(same model chain — sirf soch ka tareeqa alag). Har task ke baad BLIND
judge (answers ko A/B labels, random order) compare karta hai.

Fairness notes (honest):
  - Dono taraf same model chain (universal_llm) — raw IQ same hai.
  - MIND zyada LLM calls karta hai (4-5x) — ye uska cost hai, report mein hai.
  - Judge bhi usi provider pool se hai (alag model guarantee nahi —
    honest limitation).
  - Tasks synthetic hain — koi personal data network par nahi gaya.

Run: python scripts/mind_eval_ab.py [--tasks N] [--depth fast|deep]
Result: benchmarks/runs/mind_ab_<ts>.json + console table.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

BASE = Path(__file__).resolve().parent.parent
VERSION = "1.0.0"

PERSONA = ("Tum OKTIMAS ho — Hassan (13-14 saal) ka AI dost + strategic "
           "advisor. Imandari, sach, bina hype. Roman Urdu + English mix, "
           "short aur seedha. Numbers jahan mumkin.")

TASKS = [
    {"id": "T1-decide", "mode": "decide",
     "q": "Ek chhoti tool-app launch karni hai, budget limited. Pehle paid ads ya pehle organic content? Faisla do.",
     "review": None},
    {"id": "T2-plan", "mode": "plan",
     "q": "2 hafte mein ek PDF toolkit web app launch karni hai (2 log, part-time). Plan banao.",
     "review": None},
    {"id": "T3-review", "mode": "review",
     "q": ("PLAN: 'App 2 mahine mein banegi. Features: 40 (sab kuch). "
           "Testing aakhir mein kar lenge. Marketing launch ke din se shuru "
           "hogi. Budget: fikr nahi, baad mein dekh lenge. Team: main akele, "
           "raat ko kaam karta hoon.' Is plan ki review karo."),
     "review": True},
    {"id": "T4-rank", "mode": "rank",
     "q": "In kaam ko tarjeeh do: dashboard UI, skill hub docs, marketing site, test coverage, naya feature beta.",
     "review": None},
]

RUBRIC = ("Rubric (0-5 har ek): sach/correctness, structure (clear steps), "
          "actionable (kya karna hai), risks covered, brevity.")


def _ask(prompt: str) -> str:
    from brain.universal_llm import universal_llm
    out = universal_llm.ask(prompt, json_mode=False)
    return str(out or "")


def _ask_json(prompt: str, json_mode: bool = True):
    from brain.universal_llm import universal_llm
    try:
        return universal_llm.ask(prompt, json_mode=json_mode)
    except Exception:
        return None


def baseline_answer(task: dict) -> dict:
    """(A) plain LLM — same persona + schema instruction, ek call."""
    schema = ('{"bottom_line": "...", "key_points": ["..."], '
              '"recommendation": "...", "confidence": 0-100, "risks": ["..."], '
              '"next_action": "..."}')
    t0 = time.time()
    out = _ask("%s\n\nTASK (%s): %s\n\nSirf JSON do: %s"
               % (PERSONA, task["mode"], task["q"], schema))
    return {"text": out, "calls": 1, "sec": round(time.time() - t0, 1)}


def mind_answer(task: dict, depth: str) -> dict:
    """(B) OKTIMAS MIND pipeline."""
    import contextlib
    import io
    from brain import mind
    calls = {"n": 0}
    real_ask = _ask_json

    def counting_llm(prompt, json_mode=True):
        calls["n"] += 1
        return real_ask(prompt, json_mode=json_mode)

    t0 = time.time()
    with contextlib.redirect_stdout(io.StringIO()):
        r = mind.think(task["q"], mode=task["mode"], depth=depth,
                       llm=counting_llm)
    return {"text": json.dumps(r, ensure_ascii=False)[:12000],
            "obj": r, "calls": calls["n"],
            "sec": round(time.time() - t0, 1)}


def judge(task_q: str, ans_a: str, ans_b: str) -> dict:
    """Blind judge — random A/B labels."""
    import random
    swap = random.random() < 0.5
    a, b = (ans_b, ans_a) if swap else (ans_a, ans_b)
    prompt = ("%s\n\n%s\n\nTum ek strict evaluator ho — dono jawab alag "
              "models/engines ke hain. TASK: %s\n\n--- ANSWER A ---\n%s\n\n"
              "--- ANSWER B ---\n%s\n\n"
              "Sirf JSON: {\"scores\": {\"a\": 0-25, \"b\": 0-25}, "
              "\"winner\": \"a|b|tie\", \"why\": \"1-2 line sach\"} "
              "(25 = perfect; sach, structure, actionable, risks, brevity)."
              % (PERSONA, RUBRIC, task_q,
                 a[:6000], b[:6000]))
    out = _ask_json(prompt) or {}
    winner = str(out.get("winner", "tie")).casefold()[:4]
    if swap and winner in ("a", "b"):
        winner = "b" if winner == "a" else "a"
    # why-judge NE DEKHE HUE labels se bolta hai — swap kiye to ulta
    seen = {"a": "b" if swap else "a", "b": "a" if swap else "b"}
    return {"winner": winner, "scores": out.get("scores", {}),
            "why": str(out.get("why", ""))[:200],
            "labels_swapped": swap,
            "seen_a_was": seen["a"], "seen_b_was": seen["b"]}


def main(tasks_n: int = 4, depth: str = "fast") -> int:
    from brain import mind as _mind_gate
    os.environ.setdefault("OKTIMAS_SKILL_AUTO", "0")  # planner hint off (fair)
    print("MIND A/B EVAL v%s — %d tasks, depth=%s" % (VERSION, tasks_n, depth))
    print("(live LLM calls hongee — synthetic tasks, koi personal data nahi)\n")
    results = []
    total_calls = 0
    wins = {"baseline": 0, "mind": 0, "tie": 0}
    for task in TASKS[:tasks_n]:
        print("== %s (%s) ==" % (task["id"], task["mode"]))
        base = baseline_answer(task)
        mindr = mind_answer(task, depth)
        total_calls += base["calls"] + mindr["calls"]
        print("   baseline: %d call(s), %.1fs, %d chars | "
              "mind: %d calls, %.1fs, %d chars%s"
              % (base["calls"], base["sec"], len(base["text"]),
                 mindr["calls"], mindr["sec"], len(mindr["text"]),
                 " [SKELETON!]" if isinstance(mindr.get("obj"), dict)
                 and mindr["obj"].get("skeleton") else ""))
        j = judge(task["q"], base["text"], mindr["text"])
        total_calls += 1
        wins["mind" if j["winner"] == "b" else
             "baseline" if j["winner"] == "a" else "tie"] += 1
        print("   judge: %s | %s" % (j["winner"], j["why"][:110]))
        results.append({"task": task["id"], "baseline": base,
                        "mind": mindr, "judge": j})
    summary = {"version": VERSION, "when": time.strftime(
        "%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "depth": depth,
        "tasks_n": tasks_n, "wins": wins, "total_llm_calls": total_calls,
        "note": "judge usi provider pool se (alag model guaranteed nahi); "
                "chhota sample — trend, proof nahi", "results": results}
    out_dir = BASE / "benchmarks" / "runs"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / ("mind_ab_%s.json" % time.strftime("%Y%m%d_%H%M%S"))
    out.write_text(json.dumps(summary, ensure_ascii=False, indent=2),
                   encoding="utf-8")
    print("\n== VERDICT: mind %d — baseline %d — tie %d "
          "(%d LLM calls total) ==" % (wins["mind"], wins["baseline"],
                                       wins["tie"], total_calls))
    print("saved: %s" % out.relative_to(BASE))
    return 0


if __name__ == "__main__":
    args = sys.argv[1:]
    n = 4
    depth = "fast"
    if "--tasks" in args:
        n = int(args[args.index("--tasks") + 1])
    if "--depth" in args:
        depth = args[args.index("--depth") + 1]
    raise SystemExit(main(n, depth))
