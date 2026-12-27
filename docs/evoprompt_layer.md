# EvoPrompt Layer v1.0 — repo #46 (MIT)

**Source:** https://github.com/beeevita/EvoPrompt · **License:** MIT
(Microsoft Corporation; house-impl, upstream code copied nahi)
**Paper:** Connecting Large Language Models with Evolutionary Algorithms Yields Powerful Prompt Optimizers (Guo et al., ICLR 2024)
**Native module:** `brain/evoprompt_layer.py` · **Tool:** `evoprompt` ·
**Tests:** `tests/test_evoprompt_layer.py` (12 tests OK)

## Kya adopt kiya gaya

- **GA**: select (wheel/random/tournament) → crossover+mutation → evaluate → top-N
- **DE**: donor-based mutate/crossover → replace only if better
- Offline deterministic operators (LLM hook optional: `set_llm(fn)`)
- Scoring reuses `lmops_layer` heuristic (`set_scorer` hook bhi hai) — duplicate nahi
- Population state + run history + audit

## Commands
```
evoprompt check
evoprompt seed <name> :: p1 || p2 || p3
evoprompt show <name>
evoprompt run <name> [ga|de] [steps] [pop]
evoprompt best <name>
evoprompt history [n] | evoprompt audit [n]
```

## Attribution
Upstream: beeevita/EvoPrompt (Microsoft), MIT. House implementation; upstream code copy nahi.
