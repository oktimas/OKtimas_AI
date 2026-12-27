# MT Layer — OKTIMAS Translation Layer (Feature #4 — Wave-15/16)

> **Upstreams (MIT):** Helsinki-NLP/Opus-MT (Joerg Tiedemann 2004-2020) +
> AI4Bharat/IndicTrans2. Vendored licenses: `external/mt_translations/` —
> ORIGIN.md mein poora provenance + honest skip-reasons.
> **Tool:** `mt` (#238) — `brain/mt_layer.py`

Kya hai: OKTIMAS ka ek translation layer jo **offline-first** hai —
glossary aur (agar di jayen) local models pehle, cloud engines sirf
Hassan ke explicit ON (OKTIMAS_MT_CLOUD=1) hone par. Koi auto-download
nahi, koi hidden network nahi.

## Ops (run_tool("mt", ...))

| op | params | kya deta hai |
|----|--------|--------------|
| check | — | layer status: pairs count, adapters, cloud ON/OFF, config/audit paths |
| config_show | — | full config JSON (upstreams, adapters chain, limits, quality, privacy) |
| pairs | — | 26 pairs JSON (flores codes + opus/it2 model names) |
| models | — | OKTIMAS_MT_MODELS_DIR ke found checkpoint dirs per pair |
| detect | text | urdu_nlp detection + FLORES guess JSON |
| translate | text, to, (src) | ek translation + engine + quality gates |
| batch | text=JSON list, to | max 20 items ek saath, per-item result |
| verify | text, to | forward + FORCED back-translation similarity (difflib) |
| glossary | text=JSON {add/clear} | phrase overrides add/clear, ya base view |
| cache | (limit) | LRU cache entries |
| audit | (limit) | redacted audit rows |
| reload | — | config/env se engine rebuild |

Missing param par `? <hint>` String returned (registry-safe pattern).

## Translation flow (single policy path)

```
text → detect_script_flores (urdu_nlp reuse + extended Unicode blocks)
     → resolve_pair (26-pair registry)
     → src mismatch check (explicit src diya to honest error)
     → PIPELINE (pair forced/known):
           glossary fast-path (exact phrase, case-insensitive)
           → local_model (OKTIMAS_MT_MODELS_DIR — Marian/IT2, lazy)
           → cloud_gateway (tool_translate reuse — CLOUD-GATED)
           → llm_bridge   (universal_llm.ask_routed — CLOUD-GATED)
     → quality gates (identical_passthrough, too_short, too_long)
     → LRU cache → redacted audit (super_guard.AuditLog reuse)
```

Pehla successful engine jeetata hai; har chain-note result mein `chain`
field mein saaf likha hota hai (fail-honest, kabhi chhupa nahi).

## Pairs (26)

en/ur/hi/bn/ta/te/ml/mr/gu/pa/kn/or/as × English↔ + ur↔hi.
FLORES codes: eng_Latn, urd_Arab, hin_Deva, ben_Beng, tam_Taml, tel_Telu,
mal_Mlym, mar_Deva, guj_Gujr, pan_Guru, kan_Knda, ory_Orya, asm_Beng.
Hindi-only reverse pairs (ur-hi, hi-ur) — indic-indic direction.

## Cloud policy (privacy-first)

Default: **OFF** — sirf glossary/local_model. Cloud engines tabhi chalte
hain jab `OKTIMAS_MT_CLOUD=1` set ho. Reason honest error mein likha
aata hai: `privacy: cloud OFF — OKTIMAS_MT_CLOUD=1 karke online engines
enable`. Local models rakhne ke liye:

```
set OKTIMAS_MT_MODELS_DIR=D:\models\
# dirs, e.g. opus-mt-en-ur / indictrans2-indic-en-dist-200M
```

transformers missing ho to engine chain honestly skip karta hai, koi
crash nahi (fail-honest rule).

## Glossary (deterministic overrides)

```
run_tool("mt", op="glossary", text=json.dumps(
    {"add": {"pair": "en-ur", "phrase": "hello",
             "target": "Assalam-o-Alaikum"}}))
```

- Exact whole-phrase match (case-insensitive) => deterministic output,
  engine 'glossary'.
- Substring hits => `glossary_hints` metadata (llm_bridge prompt mein
  term consistency ke liye pass hoti hai).
- `{"clear": "en-ur"}` ya `{"clear": null}` for full wipe.

## Env

| Env | Default | kaam |
|-----|---------|------|
| OKTIMAS_MT_CONFIG | brain/data/mt_config.yaml | YAML config |
| OKTIMAS_MT_AUDIT_LOG | brain/data/mt_audit.jsonl | JSONL audit |
| OKTIMAS_MT_GLOSSARY | brain/data/mt_glossary.json | phrase overrides |
| OKTIMAS_MT_MODELS_DIR | (koi nahi) | local checkpoint root |
| OKTIMAS_MT_CLOUD | unset (OFF) | "1" => cloud adapters enable |
| OKTIMAS_MT_HUMAN_OWNER | Hassan Ali (OKTIMAS) | audit rows mein |

## Tests

`tests/test_mt_layer.py` — 55+ deterministic tests (registry parity,
script detect, resolve, glossary, cache, quality gates, batch/verify
roundtrip, audit rows/never-breaks, tool dispatch, registry wiring,
metadata). Offline — production audit/glossary kabhi touch nahi hoti
(tmp env per-test).

Reuse (no duplicates rule): brain.urdu_nlp (detect), brain.tool_registry
(tool_translate cloud gateway), brain.universal_llm (ask_routed
bridge), brain.super_guard (AuditLog + redact).
