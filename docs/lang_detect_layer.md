# Language Detect Layer — repos #44/#45/#46

**Upstreams:** `pemistahl/lingua-py`, `google/cld3`, `Mimino666/langdetect`
— Apache-2.0 licenses verbatim in `external/lang_detect/` with `ORIGIN.md`.

**Module:** `brain/lang_detect_layer.py` — stdlib-only, offline, never raises.

## Ported patterns

- **Character n-gram + unigram profiles** for 8 seed languages
  (`en, ur, hi, ar, fr, de, es, zh`), reproducible from built-in corpora.
- **Script detection** — Latin, Arabic, Devanagari, CJK, Cyrillic, Greek;
  script prior breaks ties when all scores are zero.
- **Detection** — top-k candidates (1-10), confidence + margin, optional
  language allow-list, `min_confidence` threshold and `und` result.
- **Batch** — up to 1000 lines with per-line error capture.
- **Trainable profiles** — add/replace/remove custom language profiles.
- **Audit** — append-only redacted JSONL.

## Safety

- Text caps (5k single / 50k batch), URL + path-like input rejected.
- Language names allow-listed `^[A-Za-z][A-Za-z0-9_-]{0,31}$`.
- Writes confined to `OKTIMAS_LANG_DETECT_DIR`; `clean` needs `CLEAN ALL`.
- No compiled model, no network, no secrets.

## Dispatcher / route

```python
from brain.lang_detect_layer import tool_lang_detect
r = tool_lang_detect("detect", text="the quick brown fox jumps")
```

master_brain: `lang_detect <op> [key=value ...]` (aliases `langid`, `langdet`).

## Verification

- `tests/test_lang_detect_layer.py` — **26/26 OK** (2026-11-30).
- Registry tool key: `lang_detect`.
