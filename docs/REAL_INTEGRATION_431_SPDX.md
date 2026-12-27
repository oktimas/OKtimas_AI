# Real Integration #431 — SPDX

**Date:** 2026-12-19 · **Status:** ✅ official lib binding, tests green
**Package:** `spdx-tools==0.8.5` (Apache-2.0)
**Repo:** https://github.com/spdx/tools-python

## Files
| File | Role |
|---|---|
| `brain/spdx_integration.py` | parse + validate (3 functions) |
| `brain/tool_registry.py` | `spdx_status`, `spdx_validate_document_text`, `spdx_validate_file` |
| `tests/test_spdx_real.py` | 4 offline tests |

## Capabilities
- `spdx_validate_document_text(text)` — parse (tag-value/JSON/XML/YAML auto) + `validate_full_spdx_document`; parse error → `valid: false` with message.
- `spdx_validate_file(path)` — file wrapper.

## Verification
```
python -m unittest discover -s tests -p "test_spdx_real.py" -v
-> Ran 4 tests ... OK
```
Valid SPDX 2.3 doc (1 package + DESCRIBES relationship) valid ✅; invalid doc
rejected with parse message ✅; empty/missing guards ✅.

## Limits
- Validation messages `str()` shape (spdx-tools `ValidationMessage` dataclass).
- Writer/conversion helpers abhi wrap nahi kiye (parse+validate focus).
