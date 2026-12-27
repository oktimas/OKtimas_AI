# OKTIMAS Wave H — repositories 101-120 (native integration)

Dost, ye Wave H professional integration hai. Roman Urdu style + honest sach. No time issue; no fake `done`; no hidden external sends; no secrets.

## Scope

Exact sequential user list **101-120**, integrated **one by one**, no confusion, previous OKTIMAS work preserved.

| # | Repository | OKTIMAS tool key | Native OKTIMAS capability | Optional upstream |
|---:|---|---|---|---|
| 101 | Needle in a Haystack — `gkamradt/LLMTest_NeedleInAHaystack` | `wave_h_needle_in_a_haystack` | needle builder + exact-match/F1/retrieval scoring | upstream harness optional; model calls need approval |
| 102 | CRAG Benchmark — `facebookresearch/CRAG` | `wave_h_crag` | CRAG-style answer + retrieval scoring | official CRAG harness optional; no dataset copy |
| 103 | RAGTruth — `ParticleMedia/RAGTruth` | `wave_h_ragtruth` | unsupported-claim/hallucination heuristic + answer F1 | official RAGTruth evaluator optional; no dataset copy |
| 104 | HotpotQA — `hotpotqa/hotpot` | `wave_h_hotpotqa` | exact-match/F1 + supporting-fact F1 | upstream data optional; no dataset copy |
| 105 | MuSiQue — `StonyBrookNLP/musique` | `wave_h_musique` | exact-match/F1 + unanswerable scoring | upstream data optional; no dataset copy |
| 106 | Unified Planning — `aiplan4eu/unified-planning` | `wave_h_unified_planning` | clean-room STRIPS BFS planner | `unified-planning` package in `wave-h` extra |
| 107 | Fast Downward — `aibasel/downward` | `wave_h_fast_downward` + existing `fast_downward` | existing OKTIMAS house layer + `fast_downward plan` + native STRIPS BFS + external CLI adapter | separate upstream Fast Downward; **no GPL source vendored into MIT core** |
| 108 | Pyperplan — `aibasel/pyperplan` | `wave_h_pyperplan` | clean-room STRIPS BFS planner | `pyperplan` package in `wave-h` extra |
| 109 | POMDPs.jl — `JuliaPOMDP/POMDPs.jl` | `wave_h_pomdps_jl` | POMDP interface + finite MDP value iteration | separate Julia + POMDPs.jl; no Julia package vendored |
| 110 | pomdp-py — `h2r/pomdp-py` | `wave_h_pomdp_py` | POMDP interface + finite MDP value iteration | `pomdp-py` package in `wave-h` extra |
| 111 | OpenSpiel — `google-deepmind/open_spiel` | `wave_h_openspiel` | game interface + clean-room UCB1 MCTS | `open_spiel` package in `wave-h` extra |
| 112 | Mctx — `google-deepmind/mctx` | `wave_h_mctx` | clean-room UCB1 MCTS + `mcts_search` Python API | `mctx` package in `wave-h` extra; JAX separate |
| 113 | MuZero General — `werner-duvaud/muzero-general` | `wave_h_muzero_general` | MCTS interface; **not a trained MuZero model** | optional external checkout; training needs compute review |
| 114 | AlphaZero General — `suragnair/alpha-zero-general` | `wave_h_alpha_zero_general` | MCTS interface; **not a trained AlphaZero model** | optional external checkout; training needs compute review |
| 115 | LightZero — `opendilab/LightZero` | `wave_h_lightzero` | MCTS interface; no heavy framework installed by default | `lightzero` package in separate `wave-h-lightzero` extra |
| 116 | MiniZinc — `MiniZinc/libminizinc` | `wave_h_minizinc` | model validation + external `minizinc` CLI adapter; native CNF fallback | separate MiniZinc binary; no C++ source vendored |
| 117 | Choco Solver — `chocoteam/choco-solver` | `wave_h_choco_solver` | native CNF fallback + external Choco adapter; no Java source vendored | separate Java + Choco Solver |
| 118 | Clingo — `potassco/clingo` (user list says `potassoc/clingo`; canonical upstream corrected; `potassoc` URL not cloneable) | `wave_h_clingo` | native rule checks + optional `clingo` package/CLI; native CNF fallback | `clingo` package in `wave-h` extra; CLI separate |
| 119 | cvc5 — `cvc5/cvc5` | `wave_h_cvc5` | SMT-lite boolean checks + native CNF + optional `cvc5` package/CLI | `cvc5` package in `wave-h` extra; **not full SMT without upstream** |
| 120 | PySMT — `pysmt/pysmt` | `wave_h_pysmt` | boolean/CNF checks + solver-selection adapter | `pysmt` package in `wave-h` extra; solver backend separate |

## Integration style

- Native, clean-room Python adapters; no upstream source copied into this repo.
- OKTIMAS convention preserved: `brain/` + `brain/tool_registry.py` `TOOLS`, no loose unregistered folder.
- `brain/wave_h_101_120.py` — exact repository profiles, licenses, native mapping, safety.
- `brain/oktimas_wave_h.py` — real native algorithms + honest optional upstream bridge.
- `brain/fast_downward_layer.py` — existing Fast Downward house layer extended, not duplicated.
- `brain/all_requested_repos.py` — Wave H merged with previous requests; duplicates deduped; previous entries not rewritten.
- `brain/memory_layer.py` — `mem_clear` / `mem clear confirm=true`, safe `.bak`, no project docs/secrets/log wipe.

## Registry

Master tool: `oktimas_wave_h`. Summary tool: `wave_h_status`. Existing `fast_downward` is preserved.

Examples (tool text):

```text
oktimas_wave_h check
oktimas_wave_h list
oktimas_wave_h license
wave_h_hotpotqa native score {"prediction":"The Answer","gold":"the answer"}
wave_h_unified_planning native plan {"initial":["a"],"goal":["b"],"actions":[{"name":"move","preconditions":["a"],"effects_add":["b"],"effects_del":["a"]}]}
wave_h_mctx native demo {"rollouts":200,"seed":0}
wave_h_cvc5 native sat {"clauses":[[1],[-1,2],[2]]}
wave_h_cvc5 native smt_lite {"formula":["and","a",["=>","a","b"]],"variables":["a","b"]}
wave_h_clingo upstream clingo --version dry_run=true
wave_h_clingo upstream clingo --version confirm=true
fast_downward plan {"initial":["a"],"goal":["b"],"actions":[{"name":"move","preconditions":["a"],"effects_add":["b"],"effects_del":["a"]}]}
mem clear confirm=true
```

`run_upstream` uses `shell=False`, no secrets, `dry_run`, and requires `confirm=true`. It does not install packages or fetch data. External network/command/Tier-2/Tier-3 still require explicit approval at OKTIMAS safety layer.

## Dependencies

- Core OKTIMAS dependencies unchanged; native adapters use Python standard library only.
- Optional `pyproject.toml` extra `wave-h`: `unified-planning`, `pyperplan`, `pomdp-py`, `open_spiel`, `mctx`, `clingo`, `cvc5`, `pysmt`. LightZero is separate `wave-h-lightzero`.
- `pip install -e .[wave-h]` enables optional upstream packages where the platform supports them. `pip install -e .[wave-h-lightzero]` is optional and can fail on PyPI `lightzero` sdist packaging; native LightZero adapter still works without it. No upstream source vendored; no version conflicts silently resolved; run tests after install.
- `requirements.lock.txt` core lockfile intentionally not given fake pins for optional extras.
- Separate external tools not pip-merged: Fast Downward, MiniZinc, Choco Solver + Java, Julia + POMDPs.jl, JAX, solver backends. Licenses rechecked before distribution.

## License / attribution

OKTIMAS root is MIT. No upstream source copied. Every upstream repo keeps its own license. Preserve copyright + license + notices if later vendored. Fast Downward is separate GPL-3 software; don't copy into MIT core without legal review. Benchmark datasets have separate licenses; no datasets copied. `pending-verification` means exact license scan not yet recorded. `no_code_copy` entries must not be vendored. `docs/LICENSE_COMPLIANCE.md` remains canonical compliance pack.

## Tests

```powershell
python -m py_compile brain/wave_h_101_120.py brain/oktimas_wave_h.py brain/all_requested_repos.py brain/tool_registry.py brain/fast_downward_layer.py brain/memory_layer.py tests/test_wave_h_101_120.py
python -m unittest tests.test_wave_h_101_120 tests.test_empire_kernel
python scripts/run_tests.py
python scripts/tool_census.py
python scripts/precommit_check.py --all
python scripts/verify.py --allow-onedrive
```

Added `tests/test_wave_h_101_120.py` verifies exact 101-120, no fake upstream, previous+Wave H merge, registry, STRIPS, MCTS, CNF/SMT-lite, MDP, scoring, confirm/dry-run, memory clear backup.

## Honest limitations

- Native algorithms are clean-room and small/safe; **not** a proof of full upstream parity for Fast Downward, Unified Planning, Pyperplan, POMDPs.jl, pomdp-py, OpenSpiel, mctx, MuZero, AlphaZero, LightZero, MiniZinc, Choco, Clingo, cvc5, or PySMT.
- Native RAG scorers are heuristic; official benchmarks need upstream harnesses, datasets, calibrated judges, network approval, and human spot-checks.
- `mcts` registry JSON cannot pass Python callables; use `brain.oktimas_wave_h.mcts_search`.
- No trained MuZero/AlphaZero/LightZero model, no full POMDP solver, no full SMT except upstream optional, no full ASP except upstream optional.
- Optional upstream packages not installed here; `full_upstream_verified=false`, `upstream_code_vendored=false`.
- `mem_clear` clears `brain/memory_state.json`; `memory-bank` project docs, logs, source, audit, secrets not wiped. `.bak` written when available. No hidden memory clearing.
- Existing uncommitted user changes preserved; no `git reset`, no `git clean`, no `git commit`.

## Mission check

OKTIMAS already has 3267 callable tools per `scripts/tool_census.py`, Wave G 583, license pack 2032, Empire Kernel, Real Benchmarks. Wave H adds 22 registry entries (`oktimas_wave_h`, `wave_h_status`, 20 repos) + native algorithms + honest master list + tests. This improves professional planning/reasoning/safety, **does not** prove multi-trillion-dollar empire or full upstream parity. Honest progress report required.
