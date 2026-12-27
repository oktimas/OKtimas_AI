# OPRO Layer v1.0 — repo #47 (Apache-2.0)

**Source:** https://github.com/google-deepmind/opro · **License:** Apache-2.0 (verified)
**Paper:** Large Language Models as Optimizers (Yang et al., 2023)
**Native module:** `brain/opro_layer.py` · **Tool:** `opro` · **Tests:** `tests/test_opro_layer.py` (7 tests OK)

## Kya adopt kiya gaya
- OPRO meta-prompt: objective + scored solution trajectory → propose better solution → evaluate → repeat.
- Offline deterministic proposer (no API key) + optional `set_llm(meta_prompt)` hook.
- Scoring: lmops heuristic + objective-keyword coverage (reuse), optional `set_scorer`.
- State/history/audit persisted.

## Commands
`opro check | seed <name> :: objective || s1 || s2 | run <name> [steps] | best <name> | meta <name> | history [n] | audit [n]`

## Attribution
Upstream: google-deepmind/opro, Apache-2.0. House implementation; upstream code copy nahi. Notice preserved by reference to LICENSE.
