# Indic Transliteration Layer — repos #48/#49

**Upstreams:** `AI4Bharat/IndicXlit`, `indic-transliteration/indic_transliteration_py`
— MIT licenses verbatim in `external/indic_translit/` with `ORIGIN.md`.

**Module:** `brain/indic_translit_layer.py` — stdlib-only, offline, never raises.

## Ported patterns

- **Romanization** — Devanagari, Bengali, Tamil, Telugu, Urdu (Arabic) to
  IAST-like Latin with inherent-vowel dropping, virama conjuncts and
  dependent-vowel (mātrā) handling.
- **De-romanization** — Latin back to any supported script using bare
  consonant + vowel combos (e.g. `te` → `ते`).
- **Cross-script mapping** — via the Latin intermediate (`devanagari →
  bengali`), same-script passthrough.
- **Batch** — up to 1000 lines with per-line error capture.
- **User rules** — confirm-gated add/remove of custom character mappings.
- **Audit** — append-only redacted JSONL.

## Safety

- Text caps (20k single / 50k batch), URL + short path input rejected.
- Script names allow-listed; char mapping length-capped.
- Writes confined to `OKTIMAS_TRANSLIT_DIR`; `clean` needs `CLEAN ALL`.
- No model weights, no network, no secrets.

## Dispatcher / route

```python
from brain.indic_translit_layer import tool_indic_translit
r = tool_indic_translit("transliterate", text="नमस्ते",
                        src="devanagari", dst="latin")
```

master_brain: `indic_translit <op> [key=value ...]` (alias `itrans`).

## Verification

- `tests/test_indic_translit_layer.py` — **29/29 OK** (2026-11-30).
- Registry tool key: `indic_translit`.
