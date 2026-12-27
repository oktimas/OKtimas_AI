# Zep Native Layer — `brain/zep_native.py`

Native stdlib-only port of [Zep](https://github.com/getzep/zep) (Apache-2.0)
temporal memory for OKTIMAS. No Graphiti, no Neo4j, no server, no LLM, no
network — sessions, episodes, temporal facts, entity graph and summaries all in
one atomically-written JSON file.

Repo #3 in `docs/REPO_54_INTEGRATION_TRACKER.md` was a 99-line thin adapter
(`brain/zep_integration.py`, tracker said MIT — the real licence is Apache-2.0).
That file is untouched; this is the real layer beside it, like `mem0_native`.

## Quick start

```python
from brain.zep_native import Memory

mem = Memory()                                  # brain/data/zep_native_state.json
mem.add_session("chat-1", user_id="hassan")
mem.add("chat-1", [{"role": "user",
                    "content": "I work at OKTIMAS as an AI engineer."}])
mem.add("chat-1", [{"role": "user", "content": "I live in Karachi."}])
mem.add("chat-1", [{"role": "user", "content": "Actually I live in Lahore now."}])

mem.get_facts("chat-1")                  # only Lahore — Karachi is invalidated
mem.get_facts("chat-1", valid_only=False)  # both, with valid_at/invalid_at
mem.search("chat-1", "where do I live", search_scope="facts")
```

CLI / chat router (`zepnative | zep_native | zep_layer | zepn`):

```
zep_native check
zep_native new chat1 hassan
zep_native say chat1 I work at OKTIMAS as an AI engineer.
zep_native facts chat1
zep_native search chat1 where do i work
zep_native graph chat1
zep_native summary chat1
zep_native timeline chat1
zep_native demo
```

Registry tool: `zep_native` (851 tools total after registration).

## Ported surface

| Area | Implemented |
| --- | --- |
| Sessions | `add_session` (idempotent, metadata merge), `get_session`, `list_sessions`, `delete_session`, per-session `user_id` |
| Episodes | `add(session, messages)` with role/name/timestamp/metadata, monotonic ids, `get(lastn, since)` |
| Extraction | rule-based `extract_facts` — 50+ relation keywords (`work at`, `live in`, `love`, `bought`, `is`, …), pronoun→speaker, lowercase, `my X`→`speaker's X`, filler stripping, conjunction cutting; injectable `extractor` callable |
| Temporal facts | `valid_at`, `invalid_at`, `expired_at`, `created_at`, `last_seen_at`, `mentions`, `episodes`; contradiction invalidation per `(subject, predicate)`; dedupe bumps mentions instead of duplicating |
| Fact ops | `get_facts(valid_only, limit, order=timeline/recent/mentions, subject)`, `add_fact`, `invalidate_fact`, `timeline` |
| Graph | entity nodes (name/key/labels/mentions) and weighted edges per `(source, relation, target)`; `get_nodes`, `get_edges`, `graph` |
| Search | scopes `messages` / `summary` / `facts` (single or list), `similarity` and `mmr` (`mmr_lambda`), blended 0.75·cosine + 0.25·BM25, `include_facts` |
| Summary | deterministic extractive summary (key-term sentence weighting + facts digest), cached and auto-rebuilt when the message count changes |
| Context | `build_context` → FACTS / ENTITIES / RECENT block, also returned by `add(..., return_context=True)` |
| Ops | atomic JSON persistence, `(mtime_ns, size)` cache, embedding cache, hash-chained audit, `demo()`, `bench()` |

## Design decisions

- **Facts are treated as bi-temporal, not rows.** A new `(subject, predicate)`
  with a different object sets `invalid_at`/`expired_at` on the old edge and
  appends a new one. Nothing is deleted, so "where did Hassan live in 2024?" is
  answerable from `valid_only=False` plus the timestamps.
- **Silence over invention.** No LLM means no novel relation guessed: a message
  with no known relation keyword produces no fact. An `extractor` callable can be
  injected later to run a real model without touching storage.
- **Deterministic embeddings.** Signed-blake2b hashing over words, bigrams and
  character trigrams (128-d, L2-normalised). `repo_kit.embed` was avoided because
  its `hash()` is per-process salted, which would make persistence meaningless.
- **One atomic file, one writer.** Writes go through `os.replace`; a corrupt
  file loads as an empty store instead of raising.
- **`bool` is never an `int`** and timestamps are stored as epoch seconds with
  ISO-8601 on the way out, so JSON stays stable across runs.

## Measured numbers (this machine, `bench`)

| Messages | insert ms/msg | message search ms | fact search ms | get facts ms | summary ms | state |
| --- | --- | --- | --- | --- | --- | --- |
| 100 | 0.692 | 33.3 | 21.2 | 2.9 | 17.5 | 0.10 MB |
| 300 | 0.587 | 57.2 | 53.1 | 4.4 | 16.6 | 0.29 MB |
| 800 | 1.283 | 162.6 | 184.2 | 13.9 | 114.6 | 0.78 MB |

Search is a linear scan with exact cosine, so cost grows with session size
(~0.2 ms per message per query at 128-d). Embeddings are cached per process, so
repeated searches on the same session do not re-hash message text.

## LLM mode (optional, DAHL)

Zep's `Memory` accepts an injectable `extractor` and now also a
`summarizer`. Passing `use_llm=True` auto-wires DAHL (chat completions
only — DAHL serves NO embeddings) as both. When the LLM returns triples they
are the authority; the deterministic rule extractor runs only when the LLM
returns nothing (weak/unavailable). Mixing the two used to invent a second,
garbled fact for compound sentences ("... bana raha hoon aur Python 3.15 use
karta hoon" → subject "raha hoon aur Python 3.15"), so the rules stay a
fallback, never an addition.

```python
mem = Memory(use_llm=True)   # needs DAHL_API_KEY (+ tokens allocated)
```

Live-verified 2026-11-30 with allocated tokens: three Roman-Urdu messages
yielded 9 facts (`has_name`, `works_at`, `lives_in`, `has_role`,
`wakes_up_at`) plus a real prose summary; a seven-message batch produced 12
facts in ~170 s; a two-message run after the hybrid fix produced exactly four
clean facts (`user builds OKTIMAS`, `user uses Python 3.15`, `has_name Hassan
Ali`, `lives_in Karachi`). Per-call latency swings 0.6–22 s on the free tier
(queue variance), so batches are slow by design — one LLM round trip per
message, sequential.

The client is best-effort: missing key, HTTP 402 (no tokens), 429
concurrency or a reasoning-only reply all return `None`/`[]` and Zep falls
back to rule-based extraction — it never raises. Default model is
`deepseek-ai/DeepSeek-V4-Flash-0731` (clean content, ~1 s); MiniMax M2.7
sits second because it spends its budget inside a `think` trace that the
client strips. Override with `DAHL_MODEL` / `DAHL_MODELS`.

Embeddings stay deterministic signed-hash (injectable); swap in any
OpenAI-compatible provider via `Memory(embedder=...)`.

## Honest limits

- **Without `use_llm=True`, extraction is rule-based only.** "I moved from
  Karachi to Lahore" yields `lives_in Lahore` and loses the origin; passive
  voice, nested clauses, negation ("I no longer love cricket" → `likes` with
  the wrong polarity) and multi-hop reasoning are not modelled. LLM mode
  covers most of this, but it is a per-message call (latency + cost); when it
  answers, its triples are used alone — the rule extractor only fills in when
  the LLM returns nothing.
- **Entity aliasing is not resolved.** The LLM may say `hassan` while a later
  message says `Hassan Ali`; both become graph nodes (dedupe is
  case-insensitive, not alias-aware), so fact counts can double up.
- **Contradiction detection is shallow**: same subject + same predicate, any
  different object invalidates. "works at A" and "also works at B" cannot
  coexist.
- **No cross-session graph.** Zep Cloud builds a user-level graph across threads;
  here each session owns its nodes/edges, so two sessions of the same user never
  merge.
- **No community detection, no edge invalidation by graph algorithms, no
  Graphiti ontology/labels, no reranker service, no hybrid cross-encoder.**
- **Summaries are extractive and template-ish** — a facts digest appended to
  selected sentences, not prose.
- **Single JSON file per store**: every write rewrites the whole file. Practical
  for thousands of messages, not for millions.
- **No authentication, no multi-tenant isolation beyond session names** — the
  store is a local file, protect it with filesystem permissions.
- **MMR relevance is the same blended score as similarity search**; with
  `mmr_lambda=1.0` it degenerates to similarity ordering by design.

## Tests

```
python -B tests/test_zep_native.py        # 139 tests, ~2.5 s
```

`demo()` self-checks 32 behaviours on a throwaway store (episodes, extraction,
contradiction, dedupe, graph weights, search scopes, MMR, summary caching,
context, timeline, session isolation, persistence, audit).
