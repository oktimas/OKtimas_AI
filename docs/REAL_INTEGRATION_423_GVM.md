# Real Integration #423 — Greenbone GVM / OpenVAS

**Date:** 2026-12-19 · **Status:** ✅ official lib binding, tests green
**Package:** `python-gvm==27.12.0` (GPL-3.0 library — invoke only, no code copied)
**Repo:** https://github.com/greenbone/python-gvm · **Row:** `greenbone/*`

## Files
| File | Role |
|---|---|
| `brain/gvm_integration.py` | TLS GMP client wrapper (10 functions) |
| `brain/tool_registry.py` | `gvm_status`, `gvm_config_summary`, `gvm_call`, `gvm_get_version`, `gvm_get_targets`, `gvm_get_tasks`, `gvm_get_reports`, `gvm_get_scan_configs`, `gvm_start_task` |
| `tests/test_gvm_real.py` | 5 offline tests |

## Capabilities
- `TLSConnection(hostname, port=9390, certfile, keyfile, cafile, timeout)` + `Gmp(connection, username, password)`.
- Reads: `get_version`, `get_targets`, `get_tasks`, `get_reports`, `get_scan_configs`.
- `gvm_call(method, ...)` generic GMP method; `gvm_start_task` write-gated.

## Safety
- Sandbox default (`GVM_ENV`); production gate `GVM_ENV=production` + `GVM_ALLOW_LIVE=1`.
- Write gate `GVM_ALLOW_WRITE=1` (start_task etc.).
- Credentials env: `GVM_HOST`, `GVM_PORT`, `GVM_USERNAME`, `GVM_PASSWORD`, optional cert/key/ca paths.

## Verification
```
python -m unittest discover -s tests -p "test_gvm_real.py" -v
-> Ran 5 tests ... OK
```

## Limits
- Live GMP socket ke liye GVM server + creds chahiye (is env mein nahi).
- `gvm_call` result XML string capped (20k chars) — caller parse kare.
