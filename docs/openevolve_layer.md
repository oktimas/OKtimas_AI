# OpenEvolve Layer v1.0 — repo #49 (Apache-2.0, upgrade)

**Source:** https://github.com/algorithmicsuperintelligence/openevolve · **License:** Apache-2.0 (verified)
**Native module:** `brain/openevolve_layer.py` · **Tool:** `openevolve` · **Tests:** `tests/test_openevolve_layer.py` (6 tests OK)

## Kya adopt kiya gaya
- AlphaEvolve-style evolutionary coding agent: **MAP-Elites-lite** elite map (score×size bins) + **island populations** + migration.
- Mutate/evaluate loop; evaluator **reuses** `brain.sandbox_layer` (safe exec). Optional `set_llm` / `set_scorer` hooks.
- `brain/science_batch.openevolve()` stub ko upgrade karke is layer pe delegate kiya (backward-compatible return shape).

## Commands
`openevolve check | seed <name> :: <code> | run <name> [steps] [islands] | best <name> | show <name> | history [n] | audit [n]`

## Attribution
Upstream: algorithmicsuperintelligence/openevolve, Apache-2.0. House implementation; upstream code copy nahi.
