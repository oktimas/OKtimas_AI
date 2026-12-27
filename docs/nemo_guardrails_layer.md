# NeMo Guardrails Layer v1.0 — (repo #13 / #59-nayi)

`brain/nemo_guardrails_layer.py` — input/output guardrails ka native
Python port: [NVIDIA-NeMo/Guardrails](https://github.com/NVIDIA-NeMo/Guardrails)
(**Apache-2.0**; LICENSE.md verbatim `external/nemo_guardrails/LICENSE.md`,
provenance `external/nemo_guardrails/ORIGIN.md`). Deterministic, **zero
network** unless user injects a model adapter.

## Kya milta hai

| Block | Kya |
|---|---|
| **Input rails** | user message deny/allow patterns, PII redaction (email/SSN/card) |
| **Output rails** | model response deny/allow patterns, secret redaction, refusal injection |
| **Rail registry** | `register_rail(name, fn, kind=input\|output\|both)`, rail list/show/remove |
| **Flows** | JSON config `flow_add` / `flow_run` / `flow_list` / `flow_remove` |
| **Guard checks** | `input_guard(text)` / `output_guard(text)` → verdict + guarded text |
| **Housekeeping** | runs keep-200 prune, `clean` (confirm=yes), report/stats/check views |

## Safety / privacy

- Sab local JSON state + audit jsonl (`OKTIMAS_NEMO_GUARDRAILS_AUDIT_LOG`).
- **Koi network call nahi** unless user injects model adapter.
- PII + secrets redact (`SECRET_RE`, `PII_RE`) in outputs; audit rows redacted.
- Built-in deny patterns for injection (input) and secrets (output).
- `clean` confirm-gated; rails/flows preserved on clean.

## Commands (`nemo ...` / `guardrails ...` / `ng ...`)

| Command | Kya |
|---|---|
| `nemo check` / `version` | status / v1.0.0 |
| `nemo rail add <name> <kind>` | register rail (input\|output\|both) |
| `nemo rail list` / `show <name>` / `remove <name>` | rail management |
| `nemo flow add <id> <config_json>` | add flow (JSON steps) |
| `nemo flow run <id> <text>` | run flow through rails |
| `nemo flow list` | list flows |
| `nemo input_guard <text>` | check input text |
| `nemo output_guard <text>` | check output text |
| `nemo report [n]` / `stats` | last runs / aggregate JSON |
| `nemo clean` | DRY-RUN par phir `confirm=yes` |

## Agent integration

```python
from brain.nemo_guardrails_layer import register_rail, input_guard, output_guard

register_rail("pii_filter", my_pii_fn, kind="input")
res = input_guard("user text here")
res = output_guard("model response here")
```

## Tests + proof

- `tests/test_nemo_guardrails_layer.py` — **47/47 OK** (2026-11-14, py3.10).
- Registry tool `nemo_guardrails` (8 params) — wired; master_brain route
  `^(nemo\|guardrails\|ng)\b`.
- Demo: safe flow PASS, injection BLOCK, secret output BLOCK, PII redact.
- Docs: `docs/nemo_guardrails_layer.md`.

## License obligations

- `external/nemo_guardrails/LICENSE.md` verbatim (Apache-2.0).
- Attribution: OKTIMAS NeMo Guardrails Layer = NVIDIA NeMo Guardrails
  (Apache-2.0) ke concept ka native Python port. Apache notice preserved.
