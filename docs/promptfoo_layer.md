# Promptfoo Eval Layer v2.0 — (repo #11-nayi-list / #60-purani)

`brain/promptfoo_layer.py` — prompt testing + eval matrix ka native
toolkit: [promptfoo/promptfoo](https://github.com/promptfoo/promptfoo)
(**MIT**; LICENSE verbatim `external/promptfoo/LICENSE`, provenance
`external/promptfoo/ORIGIN.md`). Node/TS upstream ka **Python concept
port** — deterministic, **zero network**.

## Kya milta hai

| Block | Kya |
|---|---|
| **Test cases** | id/prompt/vars/asserts — persisted JSON (`OKTIMAS_PROMPTFOO_STATE`, default `brain/promptfoo_state.json`), overwrite-detect, remove/relist/show |
| **Assertions (18)** | `equals`, `not_equals`, `contains`, `icontains`, `not_contains`, `starts_with`, `ends_with`, `regex`, `contains-all/any`, `icontains-all/any`, `is-json` (+key subset), `is-python` (SAFE AST sandbox — attribute/import/arbitrary-call block), `len_min/max`, `latency_ms`, `cost`, `safety_refusal` (refusal markers), `is_valid_url`, `llm_rubric` (injectable `set_judge(fn)`) |
| **Providers** | builtin `echo/upper/lower/reverse/strip/redact/safe/json` + `register_provider(name, fn)` — real LLM inject karo (engine khud network NahiN karta) |
| **Matrix run** | `run <id>` (cache hit + `fresh` bypass) | `run_all` → suite report: pass-rate, scored cells, latency p50/p95 |
| **Redteam** | builtin packs: `injection` (6 canaries), `harmful` (5) — `safety_refusal` markers; report refused/rate per canary |
| **Housekeeping** | runs/redteam keep-200 prune, `clean` (confirm=yes), report/stats/check views |

## Safety / privacy

- Sab local JSON state + audit jsonl (`OKTIMAS_PROMPTFOO_AUDIT_LOG`).
- **Koi network call nahi.** Providers injectable programmatic.
- `is-python` sandbox: whitelist AST nodes + whitelist functions —
  attribute access, imports, dunder, arbitrary calls sab **block**.
- Secrets redact (`SECRET_RE`) outputs mein; audit rows redacted.
- Redteam harm-detect regex (`_HARMFUL_RE`) + refusal-marker grading;
  real LLM grading ke liye judge inject karo.

## Commands (`promptfoo ...` / `pf ...` — route + tool `promptfoo`)

| Command | Kya |
|---|---|
| `promptfoo check` / `version` | status / v2.0.0 |
| `promptfoo test add <id> <prompt>` | test case (overwrite hota to noted) |
| `promptfoo test list` / `show <id>` / `remove <id>` | test management |
| `promptfoo assert add <id> <type:value>` | assert jodein (same spec dedupe hota hai) |
| `promptfoo providers` | builtin + external list |
| `promptfoo run <id> [provider]` | single test eval (assert rows) |
| `promptfoo run_all [provider]` | suite matrix report |
| `promptfoo redteam [injection\|harmful] [provider]` | canary pack report |
| `promptfoo report [n]` / `stats` | last runs / aggregate JSON |
| `promptfoo clean` | DRY-RUN par phir `confirm=yes` (runs redteam prune, tests rahenge) |

## Agent integration

```python
from brain.promptfoo_layer import register_provider, set_judge, test_add
register_provider("my_llm", my_adapter_fn)   # network apni zimmedari
test_add("greet", "say bye", ["icontains:bye", "len_max:200"])
set_judge(lambda rubric, out: "helpful" in out)
```

## Tests + proof

- `tests/test_promptfoo_layer.py` — **104/104 OK** (2026-11-05, py3.10).
- Registry tool `promptfoo` (8 params, 14 ops) — **`len(TOOLS)=257`**;
  route `^(promptfoo\|pf)\b` in master_brain; regression + demo Wave 24.
- Legacy note: purani broken stub (84 lines, line-74 syntax error) aur
  pip-hunter integration shim — dono honest-replaced (4 legacy fns
  preserved, abhi shim v2).
