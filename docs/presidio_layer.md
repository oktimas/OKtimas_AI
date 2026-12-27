# Presidio PII Layer v1.0 — (repo #14 / #60-nayi)

`brain/presidio_layer.py` — PII detection + anonymization ka native
Python port: [Microsoft/presidio](https://github.com/microsoft/presidio)
(**MIT**; LICENSE verbatim `external/presidio/LICENSE`,
provenance `external/presidio/ORIGIN.md`). Deterministic, **zero
network**.

## Kya milta hai

| Block | Kya |
|---|---|
| **Analyzer** | `analyze(text)` — PII detect karne ke liye built-in recognizers (email, phone, credit_card, ssn, secret) |
| **Anonymizer** | `anonymize(text, strategy)` — redact/replace/mask/hash detected PII |
| **Recognizer registry** | `register_recognizer(name, pattern, entity_type)` + custom recognizers |
| **Guard checks** | `presidio analyze` / `presidio anonymize` commands |
| **Housekeeping** | analyses/anonymizations keep-200 prune, `clean` (confirm=yes), report/stats/check views |

## Safety / privacy

- Sab local JSON state + audit jsonl (`OKTIMAS_PRESIDIO_AUDIT_LOG`).
- **Koi network call nahi.**
- PII never stored plain in audit — redacted at write time.
- Built-in deny patterns for secrets, emails, phones, cards, SSN.
- `clean` confirm-gated; recognizers preserved on clean.

## Commands (`presidio ...` / `pii ...`)

| Command | Kya |
|---|---|
| `presidio check` / `version` | status / v1.0.0 |
| `presidio recognizers` | built-in + custom list |
| `presidio recognize add <name> <pattern> <entity_type>` | custom recognizer jodo |
| `presidio recognize show <name>` / `remove <name>` | recognizer management |
| `presidio analyze <text>` | PII detect karo (entity/position/score) |
| `presidio anonymize <text> [redact\|replace\|mask\|hash]` | PII hatao/chhipao |
| `presidio report [n]` / `stats` | last analyses / aggregate JSON |
| `presidio clean` | DRY-RUN par phir `confirm=yes` |

## Agent integration

```python
from brain.presidio_layer import analyze, anonymize, register_recognizer

register_recognizer("order_id", r"ORD-\d+", "ORDER_ID")
findings = analyze("my email is test@example.com")
cleaned = anonymize("call 123-45-6789", strategy="mask")
```

## Tests + proof

- `tests/test_presidio_layer.py` — **47/47 OK** (2026-11-14, py3.10).
- Registry tool `presidio` (8 params) — wired; master_brain route
  `^(presidio\|pii)\b`.
- Demo: analyze 3 PII entities, anonymize redact/mask/hash all work.
- Docs: `docs/presidio_layer.md`.

## License obligations

- `external/presidio/LICENSE` verbatim (MIT).
- Attribution: OKTIMAS Presidio PII Layer = Microsoft Presidio (MIT)
  ke concept ka native Python port. MIT notice preserved.
