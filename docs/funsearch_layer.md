# FunSearch Layer v1.0 — repo #48 (Apache-2.0)

**Source:** https://github.com/google-deepmind/funsearch · **License:** Apache-2.0 (verified)
**Paper:** Mathematical discoveries from program search with large language models (Romera-Paredes et al., Nature 2023)
**Native module:** `brain/funsearch_layer.py` · **Tool:** `funsearch` · **Tests:** `tests/test_funsearch_layer.py` (7 tests OK)

## Kya adopt kiya gaya
- Evolutionary program/function search: seed code → mutate → evaluate → keep best (islands-lite population).
- Evaluator **reuses** `brain.sandbox_layer` (safe local exec, no duplicate judge).
- Optional `set_llm` / `set_scorer` hooks. Offline/stdlib-only. History + audit.

## Commands
`funsearch check | seed <name> :: <code> | run <name> [steps] | best <name> | show <name> | history [n] | audit [n]`

## Attribution
Upstream: google-deepmind/funsearch, Apache-2.0. House implementation; upstream code copy nahi.
