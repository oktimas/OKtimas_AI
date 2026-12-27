# Real Integration #599–#602 — E-Signature (DocuSign · Dropbox Sign · Adobe Sign · SignNow)

**Date:** 2026-12-21 · **Status:** ✅ official SDKs + clean-room REST, tests green
**Module:** `brain/esign_integration.py` · **Tests:** `tests/test_esign_real.py` (16/16 OK)

---

## 1. Coverage

| Row | Platform | Binding | Base URL |
|---|---|---|---|
| 599 | DocuSign eSignature | official `docusign-esign==9.0.0` (MIT) | `https://demo.docusign.net/restapi` (sandbox) / production host |
| 600 | Dropbox Sign | official `dropbox-sign==2.1.0` (MIT) | `https://api.hellosign.com/v3` |
| 601 | Adobe Sign | clean-room native REST (httpx) | `https://api.na1.echosign.com/api/rest/v6` |
| 602 | SignNow | clean-room native REST (httpx) | `https://api.signnow.com` |

## 2. Verified SDK/API surface

- **DocuSign:** `ApiClient(host)`, `set_default_header("Authorization", "Bearer ...")`, `EnvelopesApi(client)` → `list_status_changes(account_id, **kwargs)`, `get_envelope(account_id, envelope_id)`, `create_envelope(account_id, envelope_definition=EnvelopeDefinition(**data))`.
- **Dropbox Sign:** `Configuration(host=..., access_token=...)`, `SignatureRequestApi(client)` → `signature_request_list(account_id)`, `signature_request_get(id)`, `signature_request_send(signature_request_send_request=...)`.
- **Adobe Sign:** `GET /users/me`, `GET /agreements`, `GET /agreements/{id}` (Bearer).
- **SignNow:** `GET /user`, `GET /document`, `GET /document/{id}` (Bearer).

## 3. Safety

- Sandbox default (`ESIGN_ENV`); production `ESIGN_ENV=production` + `ESIGN_ALLOW_LIVE=1` (Tier 3).
- Envelope send/create (DocuSign send, Dropbox Sign send) requires `ESIGN_ALLOW_WRITE=1` — external legal-action side effect.
- Tokens only from env: `DOCUSIGN_ACCESS_TOKEN`+`DOCUSIGN_ACCOUNT_ID`, `DROPBOX_SIGN_ACCESS_TOKEN`, `ADOBE_SIGN_ACCESS_TOKEN`, `SIGNNOW_ACCESS_TOKEN`; never logged.
- Tests offline: SDK client construction, builders, gates, guards.

## 4. Verification

```
python -m unittest discover -s tests -p "test_esign_real.py" -v
-> Ran 16 tests ... OK
```

## 5. Limits (honest)

1. Live sends/calls ke liye real tokens/accounts chahiye — is env mein live calls verify nahi hue.
2. DocuSign OAuth JWT/authorization-code flow wrap nahi ki — access token caller laata hai.
3. Dropbox Sign send ke liye SDK model (`SignatureRequestSendRequest`) ko flat dict expected hai; complex nested fields SDK ke typed models se behtar.
4. Adobe Sign base URL region-specific ho sakti hai — `ADOBE_SIGN_BASE_URL` se override karein.
