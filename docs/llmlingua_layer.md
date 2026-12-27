# LLMLingua Layer — native prompt compression (`brain/llmlingua_layer.py`)

Status: **DONE** (54-repo queue, row #43 — pehle `NONE`, ab NATIVE).
License: MIT (microsoft/LLMLingua, `Copyright (c) Microsoft Corporation.`) —
verbatim `external/llmlingua/LICENSE`. Stdlib-only, offline, deterministic,
zero API keys.

## Kyun (gap)

`brain/llmlingua_integration.py` sirf `import llmlingua` stub tha (package
installed nahi) — yani **koi compression nahi**. Lambe context/RAG prompts
har call par poore tokens bhejte the: mehnga aur slow. Row #43 `NONE` tha.

## Kaam kaise karta hai

```
text ──► segmentation ──► protected spans ──► scoring ──► budgeted prune ──► rebuild
         (prose sentences,   (code fences,      (sentence prior  (protected      (gaps +
          code, JSON,         numbers, URLs,     + bigram          always kept,   newlines
          lists, headings)    quotes, negations, surprisal)       fill to target) preserved)
                              identifiers)
```

1. **Tokenizer** — `\w+` aur punctuation spans, original char offsets ke saath
   (alignment ke liye). Token count approximation hai (BPE nahi) — docs ke
   Limitations mein likha hai.
2. **Segmentation** — prose sentences, code fences, JSON/XML lines, list items,
   headings, blank lines. Code/JSON/blank **protected** hain.
3. **Protected tokens** — numbers (`3`, `3.14`, `$500`), URLs/emails,
   quoted strings, `snake_case` / `camelCase` / `UPPER` identifiers, aur
   instruction/negation words (`must`, `never`, `not`, `only`, `important`,
   `ensure`, `avoid`, …). **Ye kabhi drop nahi hotay.**
4. **Scoring** — sentence prior (instruction hits, numbers, uniqueness, `?`,
   edge sentences) + per-token **surprisal** from an interpolated bigram LM
   built on the prompt itself (upstream ka perplexity signal, bina model).
   Negation ke baad uska object bhi anchor hota hai (`not skip` → dono), warna
   meaning toot jata hai.
5. **Budgeted prune** — target = `max_tokens` ya `ceil(tokens × rate)`;
   protected pehle, phir highest-score tokens se budget bharo. Kabhi expand
   nahi karta.
6. **Rebuild** — kept tokens + original whitespace gaps/newlines; dropped text
   wapas nahi aata (bug fix ke baad — neeche note).

## API

```python
from brain import llmlingua_layer as L

out = L.compress(long_prompt, rate=0.5, preset="balanced",
                 instruction="Summarize precisely",
                 question="What are the limits?",
                 price_per_1k=0.002)
# {'compressed_prompt': ..., 'origin_tokens': 191, 'compressed_tokens': 96,
#  'ratio': 0.5026, 'saved_tokens': 95, 'saved_cost': 0.00019,
#  'protected_tokens': 61, 'warnings': [], 'alignment': [(start, end), ...]}
```

Baaki: `compress_batch([...])`, `iterative_compress(long_text, window=40)`,
`explain(text)` (per-segment score/kept view), `count_tokens(text)`,
`stats_view()`, `demo()`, `bench(chars)`, `reset_stats()`.

**Presets:** `lite` 0.8 · `balanced` 0.5 · `aggressive` 0.3 · `rag` 0.4 ·
`code` 0.7 · `json` 0.9.

## Tool (`llmlingua`) / command (`llmlingua`)

```
llmlingua check | stats | presets
llmlingua tokens <text...>
llmlingua compress <rate> <text...>
llmlingua explain <text...>
llmlingua batch <rate> <json list>
llmlingua iterative <text...>
llmlingua demo | bench [n] | audit [n] | verify | reset
```

Registry tool `llmlingua` args: `op, text, rate, preset, instruction, question,
max_tokens, price_per_1k, limit`.

## Verification (measured, is repo mein)

`tests/test_llmlingua_layer.py` — **92/92 OK** (`python -m unittest
tests.test_llmlingua_layer`, ~6s): tokenizer spans, segmentation kinds +
contiguity, protected tokens, gap handling, bigram model, ratio behaviour
(0.3/0.5/0.8), identity at rate 1.0, determinism, code/numbers/negation
preservation, protected-floor, instruction+question kept, `max_tokens`,
`saved_cost` math, alignment bounds, kept+dropped math, punctuation spacing,
Urdu text, idempotence, stats persistence + corrupt state, explain, batch,
iterative windows, demo checks, bench, tool ops, router, audit chain + tamper +
no-prompt-logging + secret masking, 6-thread concurrency (30 runs).

Measured on this machine (`demo()`, 191-token fixture, 61 protected tokens):

| rate | compressed tokens | ratio | saved | warnings | ms |
|---|---|---|---|---|---|
| 0.3 | 61 | **0.3194** | 130 | `protected_floor` | 66.7 |
| 0.5 | 96 | **0.5026** | 95 | — | 35.5 |
| 0.8 | 153 | **0.8010** | 38 | — | 24.0 |

`demo()["checks"]`: deterministic ✔, never-expands ✔, keeps code block ✔,
keeps negation ✔, keeps number limits ✔, keeps instruction word ✔.

`bench(6000)` — 6,000 chars / 967 tokens: 0.3 → 291 tokens (0.3009) 72 ms ·
0.5 → 484 (0.5005) 94 ms · 0.8 → 774 (0.8004) 97 ms.

**Bug jo pakda gaya:** pehla kept token late hone par rebuild purana prefix
(dropped text) wapas jod deta tha, is liye 0.3 pe ratio 0.50 aa raha tha. Fix
ke baad output tokens == kept tokens exactly (test: `output_tokens_match_kept_tokens`).

## Limitations (honest)

- Tokenizer `\w+` + punctuation approximation hai, LLaMA BPE nahi — counts
  provider ke tokenizer se ±10-15% different ho sakte hain. Ratio internally
  consistent hai; billing ke liye provider ka counter final hai.
- Importance signal doc-local bigram surprisal hai, trained small LM nahi —
  upsteam ke neural perplexity jaisi quality ka **claim nahi** karta (koi
  comparative benchmark nahi chalaya).
- Structured content (code/JSON/blank lines) **compress nahi hota** by design
  — is liye code-heavy prompt par `protected_floor` warning aata hai aur ratio
  target se upar reh jata hai.
- Sentence-level hard dropping nahi hai (soft sentence prior + token budget);
  is liye ek poori sentence ke sirf kuch tokens bach sakte hain. Coarse
  filtering chahiye to `iterative_compress` windows use karo.
- `MAX_INPUT_CHARS = 200 000`; state file single-writer (stats counters).
- Koi GPU/model/training nahi; speed pure-Python (6000 chars ~ 70-100 ms).

## Files

- `brain/llmlingua_layer.py` — implementation (tokenizer, segmentation,
  protected spans, bigram LM, compression, stats, tool, router)
- `tests/test_llmlingua_layer.py` — 92 tests
- `external/llmlingua/{LICENSE (MIT verbatim), ORIGIN.md}`
- Registry: tool `llmlingua`; routes `llmlingua|promptzip` in
  `brain/master_brain.py`; `brain/llmlingua_integration.py` ab layer ko
  delegate karta hai
