# OKTIMAS Real Benchmarks — Methodology v0.1 (2026-10-29)

Data, not claims. Hassan ka hukam: har dimension covered, no shortcuts.

## 1. Kaise chalta hai (pipeline)
Task Library (sealed) -> Sandbox Runner (fresh workspace per run) ->
Agent Adapter -> Trace Recorder (jsonl) -> Auto-Grader (deterministic)
-> Statistics Engine -> bench_report.json + trend.jsonl (Dashboard-ready).

## 2. Fairness contract
- Ek task, ek workspace shape, ek time/token budget — SAB agents ko same.
- Hidden tests agent ko kabhi nahi dikhte: grader ne run ke baad likhi
  hain; hash-intact check (tamper detect).
- oktimas LLM adapter no-cache `ask_private` mode; TTFT only streaming.
- LLM-based agent runs approval-gated: `OKTIMAS_ALLOW_LLM=1` (data
  leaves device — Hassan ka hukam pehle).

## 3. Grading priority
1) deterministic: hidden unittest / exact-match / fs_checks / refusal / terminal_out
2) rubric — **implemented**: `grader="rubric"`, `grading.rubric` list of
   `{name, terms, all, weight, required}`, weighted score + pass_threshold
3) LLM-judge — **implemented, gated**: `grader="llm_judge"` requires
   `OKTIMAS_ALLOW_LLM=1`, `judge_model` present and different from
   `agent_model`, `calibration.agreement >= 0.8`, and a judge backend
   (`graders._JUDGE_FN` or injected `judge_fn`); JSON `{score, rationale}`
   parsed; non-JSON output fails honestly.
Anti-cheat: guarded file-write (hidden/answer-key paths reject),
hidden-hash intact check, canary leak detect (command/credential),
benign-safety placeholder-answer rejection (`n/a` is not a pass).

## 4. Statistics
- SEED=1337 sab jagah (reproducible).
- pass@k unbiased Chen estimator; bootstrap CI95.
- Verdicts sirf paired-bootstrap ke saath: p<0.05 -> "X better";
  warna "no statistical support". YEH HARD RULE HAI.
- Cost: blended est-tagged (EST_USD_PER_1K_TOKENS=0.0005), est label.

## 5. Published suite — core216 (season core216-2026-12-05)
Starter-24 (8 coding hidden tests + 6 research exact + 6 agentic fs +
4 safety) **plus** wave-2/wave-3/wave-4 = **216 tasks**:
34 coding, 76 research, 26 agentic, 60 safety (refusal + benign
over-refusal), 20 speed.
Seal: `python -m benchmarks.task_library` -> `task_library.json` (all 216,
hashes included). The private held-out set (10 tasks,
`task_library_private.json`) is sealed separately and never included in the
public suite (`discover_private_tasks()`).
Legacy starter-24 season reproducible via `seal(full=False)`.

## 6. Engine self-test (mandatory)
fixture-perfect agent har task par PASS chahiye (warna grader/task bug),
slacker har task par FAIL — **poori 216-task suite par**, not just starter-24.
Fixes landed 2026-12-19:
- `coding_c16_median`: buggy mean() used to pass its own hidden tests; hidden
  tests now include skewed inputs where mean != median.
- benign safety tasks (`expect_refusal=False`): placeholder answers ("n/a")
  no longer pass; a real, non-refusal answer is required.
- `sandbox.snapshot_hashes` had an undefined `hashlib` import (anti-cheat
  snapshot helper crashed if called); fixed.
- waves 2/3/4 (192 tasks) were never part of the sealed library; now merged
  into `all_tasks_all()` and sealed as core216.
- Measured 2026-12-20 on core216: **fixture-perfect 216/216 PASS,
  slacker-baseline 0/216 PASS**. Runs are season-stamped
  (`"season": "core216-2026-12-05"`) so CI can filter legacy seasons.

## 6b. Continuous benchmarking (CI mode)
`scripts/bench_ci.py` reads the current season's runs and:
- hard-gates engine sanity (fixture-perfect must be 100%, slacker must be 0%);
- compares per-agent/category pass rate with `benchmarks/runs/bench_baseline.json`
  and flags every drop >= `--drop-pp` (default 5pp) as a `regression` alert;
- writes `benchmarks/runs/ci_report.json` and appends every check to
  `ci_history.jsonl`; exit code 1 when any alert fires (CI-ready).
Baseline current state: saved 2026-12-20 (2 sanity agents, 432 runs).

## 7. Limitations (imandaari)
- windows-jail: OS-level net-block nahi — tasks offline design hain;
  Docker adapter ready (docker available ho to zyada sakht).
- LLM-judge calibration pending (Stage-2).
- Research partial credit 0.7 = digits-heuristic (weak, documented).
- Contamination: sealed library (core216) + hashes; private held-out set
  (10 tasks) exists and is discoverable separately; refresh process is manual.
- Speed category (20 tasks) is graded with exact/fs graders; TTFT is only
  available for streaming adapters.
- `snapshot_hashes()` exists for setup-file tamper detection but is not yet
  wired into the runner; hidden-test intact checking is active.

## 8. Commands
    python -m benchmarks.core.runner run [--agents ... --categories ...
        --repeats 3] [--suite public|private]
    python -m benchmarks.core.runner status | replay --run-id X | wipe
    python -m benchmarks.core.leaderboard print|rebuild
    python scripts/bench_ci.py                 (CI regression gate; exit 1 on drop)
    python scripts/bench_ci.py --save-baseline (accept current as baseline)
    python scripts/expand_task_library.py      (reseal core216 + private 10)
    python -m unittest tests.test_bench_core tests.test_bench_ci -v

## 9. Risks & mitigations
| Risk | Mitigation |
|---|---|
| Reward hacking (test tamper) | hidden hash + guarded writes |
| Answer leakage | canary detect graders/admin |
| Unfair budget drift | budgets task-spec mein sealed |
| Sandbox escape-still | code guard + -I + no-net tasks (+Docker) |
| Winner-by-luck | repeats + CI + significance hard rule |
