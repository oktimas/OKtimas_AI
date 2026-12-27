# GPTCache Layer — native semantic cache (`brain/gptcache_layer.py`)

Status: **DONE** (54-repo queue, row #44 — pehle `NONE`, ab NATIVE).
License: MIT (zilliztech/GPTCache) — verbatim `external/gptcache/LICENSE`.
Stdlib-only, offline, deterministic. **Koi API key nahi chahiye.**

## Kyun (gap)

`brain/gptcache_integration.py` naam ka ek adapter tha jo bas `import gptcache`
karta tha (package installed hi nahi) aur `memory_layer` ko wrap karta tha.
Yani: koi cache nahi, koi embedding nahi, koi similarity evaluation nahi,
koi TTL/eviction/hit accounting nahi. Har repeated prompt dobara LLM call =
paisa + latency waste. Row #44 `NONE` tha.

## Architecture (upstream ke 5 components, native)

```
prompt ──► normalize (NFKC + casefold + whitespace)
            │
            ├─► cache key = sha256(scope ⊕ normalized prompt)
            │      scope = (ns, model, system prompt, params)
            │
            ├─► stage 1: exact key hit?  ──► hit (similarity 1.0)
            │
            ├─► stage 2: token inverted index (scope ke andar)
            │      candidates = union(query content tokens)  (+ vector fallback)
            │
            ├─► stage 3: similarity = 0.65 * weighted-Jaccard
            │                        + 0.35 * cosine(hashing embedder)
            │      >= threshold ? ──► semantic hit
            │
            └─► miss ──► cached_call() llm_fn chalata hai, phir put()
```

Isolation: `scope` mein model, system prompt aur params (temperature,
max_tokens, …) hashed hote hain — is liye **doosre model/temperature ka
jawab kabhi hit nahi hota**, chahe text bilkul same ho.

## Storage backends

| Backend | Kab | Kya |
|---|---|---|
| `json` (default) | chhote/medium cache | ek atomic document, `os.replace` |
| `sqlite` | bade cache, row updates | WAL + `BEGIN IMMEDIATE` transaction |

`OKTIMAS_GPTCACHE_BACKEND=json|sqlite`. State path: `brain/data/gptcache_state.json`
(ya `.sqlite`), override `OKTIMAS_GPTCACHE_STATE`; audit `brain/data/gptcache_audit.jsonl`
override `OKTIMAS_GPTCACHE_AUDIT`.

Durability throttled hai (`SAVE_THROTTLE_S = 2.0`): cache derived data hai, is
liye har lookup par poori file likhna waste hoga. `save()` / `flush()` forced
write karte hain (tests aur shutdown ke liye).

## Python API

```python
from brain import gptcache_layer as C

# 1) direct put / lookup
C.put("how to install docker on windows", "1. Download Docker Desktop …",
      model="gpt-4o", params={"temperature": 0.0},
      tokens_in=40, tokens_out=180, cost=0.0021)

hit = C.lookup("how do i install docker on windows", model="gpt-4o",
               params={"temperature": 0.0})
# {'hit': True, 'match': 'semantic', 'similarity': 0.93, 'entry': {...}}
```

```python
# 2) cache-first LLM wrapper — llm_fn aap dete ho, koi network khud nahi
answer = C.cached_call(my_llm, "summarize this article", model="gpt-4o",
                       ns="writer", ttl=3600, tokens_in=1200, cost=0.004)
```

```python
# 3) namespaces: per-ns threshold / ttl / policy / caps
cache = C.get_cache()
cache.configure("research", threshold=0.82, ttl=86400, policy="lfu",
                max_entries=20000, eval_mode="hybrid", sliding=True)
```

```python
# 4) durability + housekeeping
cache.flush()                 # forced write
cache.evict(force=True)       # expired entries everywhere
cache.clear("research", confirm=True)   # destructive: explicit confirm only
cache.export_ns("research")   # JSON payload
```

Baaki: `put_many`, `warm` (bulk prefill: list / `{"entries": [...]}` / JSON
text), `search` (vector diagnostics), `list_entries`, `get(key)`,
`delete(key)`, `import_entries`, `stats_view`, `demo`, `bench`,
`similarity_score(a, b)`, `set_embedder(embedder)`.

## Tool (`gptcache`) / command (`gptcache`)

```
gptcache check
gptcache stats
gptcache ns
gptcache list [ns]
gptcache get <ns> <prompt...>
gptcache put <ns> {"prompt": "...", "response": "...", "model": "..."}
gptcache warm <ns> {"entries": [{"prompt": "...", "response": "..."}]}
gptcache search <ns> <prompt...>
gptcache delete <key>
gptcache evict [ns]
gptcache flush <ns> yes
gptcache config <ns> {"threshold": 0.85, "ttl": 3600, "policy": "lru"}
gptcache export <ns>
gptcache demo
gptcache bench [entries]
gptcache audit [n]
gptcache verify
```

Registry tool `gptcache` ke richer args: `op, prompt, response, model, system,
params (JSON), ns, ttl, threshold, tokens_in, tokens_out, cost, key, options,
confirm, limit, payload, entries` (`warm` aur `import` payload Lete hain).

## Verification (measured, is repo mein)

`tests/test_gptcache_layer.py` — **118/118 OK** (`python -m unittest
tests.test_gptcache_layer`, ~3.4s):

- Normalization (case/space/punctuation/NFKC/Urdu tokens), content tokens,
  stem/synonym/contraction handling, hashing embedding norm + determinism.
- Exact hit, paraphrase hit, entity-swap miss (`france` vs `spain`),
  `install` vs `uninstall` miss, threshold 1.0 / `eval_mode="exact"` gating.
- Isolation: model, params (temperature), system prompt, namespace — sab par
  zero leak (demo bhi 24 cross-checks karta hai).
- TTL fixed + sliding, expiry counting, LRU/LFU/FIFO/max_bytes eviction,
  per-namespace caps.
- JSON + SQLite roundtrip (semantic hit reload ke baad bhi), corrupt state
  survive, config/stats persistence, export/import.
- Stats: lookups/hits/misses/hit-rate, saved tokens/cost/ms, per-ns breakdown.
- Delete/clear (confirm ke baghair kuch delete nahi hota), audit chain verify
  + tamper detect + secrets never logged, tool bridge + command router,
  `cached_call` (llm_fn sirf ek dafa chalta hai), 6-thread concurrent
  put/lookup (90 entries, zero error).

Measured on this machine (`demo()` + `bench(2000, 200)`):

| Metric | Value |
|---|---|
| Exact hit rate | **1.000** |
| Paraphrase hit rate (8-pair fixture) | **0.875** (7/8) |
| Distractor false hits (8 near-miss pairs) | **0** |
| Isolation leaks (model/params/ns cross) | **0** |
| Lookup latency, exact, 2 000 entries | **1.5 ms** |
| Lookup latency, semantic miss, 2 000 entries | **29.8 ms** |
| Put latency, 2 000 entries | **~2.9 ms** |
| Build 2 000 entries | **5.9 s** |
| State size, 2 000 entries (256-d vectors) | **4.3 MB** |
| Default threshold | **0.75** |

Threshold ka measured gap (fixture): max distractor score **0.736**, min
accepted paraphrase **0.781** — tight, is liye default 0.75 rakha gaya aur
per-namespace tuning diya gaya. Pure cosine se ye separation nahi mil rahi thi
(paraphrase 0.66–0.88 vs distractor 0.63–0.87), is liye length-weighted
lexical Jaccard ko 65% weight diya gaya — wahi "france vs spain" aur
"install vs uninstall" ko pakadta hai.

## Limitations (honest)

- **Lexical-hashing embedding** hai, neural nahi. Door paraphrase
  (`write a python function …` vs `write python code …`) miss ho jati hai —
  fixture par 8 mein se 1. Asli semantic recall ke liye `set_embedder()` se
  local model plug karo (koi paid API zaroori nahi).
- Persistence throttled (≤2s writes at risk on hard crash); `flush()` se
  forced.
- Single-writer only; multi-process/distributed cache upstream ka feature
  hai, yahan nahi.
- `eval_mode="semantic"` bhi exact key pehle check karta hai (by design).
- Token index per scope capped 64 tokens per entry — bohat lambe prompts ka
  semantic recall thora kam ho sakta hai (exact key phir bhi kaam karta hai).
- Har entry ki vector 256 floats (dim configurable) — 100k entries par state
  file bara ho jayega; `max_entries`/`max_bytes` caps isi liye hain.
- `sqlite` backend `save()` poore document ko upsert karta hai (row-wise
  diff nahi) — JSON se tez hai par O(n) hai.

## Files

- `brain/gptcache_layer.py` — implementation (embedder, evaluator, backends,
  cache, tool, router)
- `tests/test_gptcache_layer.py` — 118 tests
- `external/gptcache/{LICENSE,ORIGIN.md}` — provenance + parity table
- Registry: tool `gptcache`; command route `gptcache|semcache|gpt_cache` in
  `brain/master_brain.py`
- State: `brain/data/gptcache_state.json` (+ `.sqlite` backend option);
  audit: `brain/data/gptcache_audit.jsonl`
