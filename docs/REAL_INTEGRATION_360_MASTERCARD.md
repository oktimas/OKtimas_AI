# Real Integration #360 — Mastercard (OAuth1 signer + JWE encryption)

**Date:** 2026-12-19 · **Status:** ✅ real binding, tests green
**Official repos:** [oauth1-signer-python](https://github.com/Mastercard/oauth1-signer-python) ·
[client-encryption-python](https://github.com/Mastercard/client-encryption-python)
**Licence:** MIT · **Hosts:** `https://sandbox.api.mastercard.com` / `https://api.mastercard.com`

---

## 1. Kya verify hua

Mastercard org ke **official MIT libraries** mil gayi:
- `mastercard-oauth1-signer` (PyPI 1.10.0) — OAuth1 RSA-SHA256 / RSA-PSS-SHA256
  Authorization header, PKCS#12 signing key se.
- `mastercard-client-encryption` (PyPI 1.23.3) — JWE (RSA-OAEP-256 + A256GCM)
  aur field-level encryption.

Environment notes (honest):
- Signer PyPI metadata `Python <3.14`; env Python 3.15 — installed with
  `--ignore-requires-python`, **verified import + header generation**.
- Encryption lib needs `Crypto` → `pycryptodome 4.8.0` installed.

## 2. Files

| File | Role |
|---|---|
| `brain/mastercard_integration.py` | 7 functions: config, OAuth header, JWE encrypt/decrypt, signed API request |
| `brain/tool_registry.py` | 6 `mastercard_*` tools (lazy) |
| `tests/test_mastercard_real.py` | 7 offline tests (generated PKCS#12 + JWE roundtrip) |
| `requirements.txt` | 3 pinned libs + Python-cap note |
| `docs/REAL_INTEGRATION_360_MASTERCARD.md` | ye doc |

## 3. Capabilities

| Tool | Kaam |
|---|---|
| `mastercard_status` / `mastercard_config_summary` | self-check, secret-free config |
| `mastercard_oauth_header` | OAuth1 Authorization header (RSA-SHA256 default / RSA-PSS) |
| `mastercard_jwe_encrypt` | JWE encrypt given fields (RSA-OAEP-256/A256GCM) |
| `mastercard_jwe_decrypt` | JWE decrypt given encrypted fields |
| `mastercard_api_request` | signed API request (sandbox default, production gated) |

## 4. Safety

- **Sandbox default:** `MASTERCARD_ENV` unset → sandbox host.
- **Production gate:** `MASTERCARD_ENV=production` + `MASTERCARD_ALLOW_LIVE=1` (Tier 3).
- Keys/secrets sirf env/paths se: `MASTERCARD_CONSUMER_KEY`,
  `MASTERCARD_SIGNING_KEY` (PKCS#12), encryption cert/decryption key; never logged.
- Koi money movement nahi — sirf signing + encryption + signed request.

## 5. Verification

```
python -m unittest discover -s tests -p "test_mastercard_real.py" -v
-> Ran 7 tests ... OK (3.7s)
```

Includes: real PKCS#12 signing header, JWE encrypt→decrypt roundtrip,
credential/production gates.

## 6. Limits (honest)

1. Upstream `client_encryption` decrypt `json.loads` karta hai — **scalar string
   fields** ka roundtrip fail karta hai; object/JSON fields kaam karte hain
   (test object field se verify hua). Scalar fields ke liye payload ko
   `{"field": {"value": "..."}}` shape mein bhejna behtar hai.
2. Live calls ke liye Mastercard Developers project credentials chahiye.
3. JWE config encryption cert + decryption key dono maangta hai; sirf ek
   direction ke liye bhi config banana padta hai (library constraint).
