# CTranslate2 Layer — repo #12 (OpenNMT/CTranslate2)

**Upstream:** `OpenNMT/CTranslate2` — **MIT** (verbatim `LICENSE` in
`external/ctranslate2/`, SHA256
`9C508DB56103485F3F4985CD7793ACD19E40692008E30AF5D5B3426A11AD55EF`).

**Module:** `brain/ctranslate2_layer.py` — stdlib-only, no C++ runtime,
no network, no model weights, never raises.

## Ported patterns

- **Model registry** — src/tgt language, `int8`/`float16`/`float32`
  quantization, deterministic fingerprint, size estimate, confirm-gated remove.
- **Tokenizer** — punctuation-aware, Urdu-safe (`۔ ، ؛`), lowercase option.
- **Translation** — injectable candidate function (no external model), beam
  cap 1-16, length penalty, JSONL cache keyed by model/text/beam/penalty,
  deterministic `dry_run`.
- **Batch** — capped chunks (1-128), up to 1000 lines, per-item cache status.
- **Benchmark** — injectable clock, tokens/sec.
- **Audit** — append-only redacted JSONL.

## Safety

- Names/URI/path input validated and length-capped; URL input rejected.
- Writes confined to `OKTIMAS_CT2_DIR`; `clean` requires `CLEAN ALL`.
- No credential or text payload is logged unredacted.

## Dispatcher / route

```python
from brain.ctranslate2_layer import tool_ctranslate2
r = tool_ctranslate2("model_add", model="en-ur-small")
r = tool_ctranslate2("translate", model="en-ur-small",
                     text="hello world", dry_run=True)
```

master_brain: `ctranslate2 <op> [key=value ...]` (alias `ct2`).

## Verification

- `tests/test_ctranslate2_layer.py` — **30/30 OK** (2026-11-30).
- Registry tool key: `ctranslate2`.
