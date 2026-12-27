# Real Integration #444–#447 — SAML (SimpleSAMLphp / Shibboleth) + LDAP (389 DS / OpenLDAP)

**Date:** 2026-12-20 · **Status:** ✅ clean-room SAML parser + ldap3 client, tests green
**Modules:** `brain/saml_integration.py`, `brain/ldap_integration.py`

---

## 1. Sach / reality check

* #444 SimpleSAMLphp (GPL-3.0) aur #445 Shibboleth (Apache-2.0) — dono SAML 2.0
  IdP/SP platforms hain. Koi Python SDK nahi; real integration = **SAML metadata
  XML** parse/validate (clean-room, defusedxml — XXE-safe).
* #446 389 Directory Server aur #447 OpenLDAP — LDAP servers. Real integration =
  **ldap3** library se read-only directory queries (bind, root DSE, whoami, search).

## 2. Files

| File | Role |
|---|---|
| `brain/saml_integration.py` | metadata parse + structural validation + gated fetch (5 functions) |
| `brain/ldap_integration.py` | ldap3 TLS/socket client: whoami, root DSE, search (6 functions, read-only) |
| `brain/tool_registry.py` | `saml_*` (4), `ldap_*` (5) tools |
| `tests/test_saml_real.py` | 8 offline tests |
| `tests/test_ldap_real.py` | 5 offline tests |

## 3. Capabilities

**SAML**: `saml_parse_metadata(xml)` → entities (entityID, roles idp/sp, SSO/ACS
endpoints, certificates count); `saml_validate_metadata(xml)` → structural issues;
`saml_fetch_metadata(url)` → network gate (`SAML_ALLOW_NETWORK=1` / `allow_network=True`).

**LDAP**: `ldap_whoami()`, `ldap_root_dse()` (vendor + naming contexts),
`ldap_search(base_dn, filter, attributes, size_limit)` — read-only. Server URL
parsing: `ldap://host:389`, `ldaps://host:636`, bare `host`, STARTTLS via
`LDAP_START_TLS=1`.

## 4. Safety

- SAML network fetch gated; parse/validate offline.
- LDAP read-only (no add/modify/delete exposed); `LDAP_ENV=production` + `LDAP_ALLOW_LIVE=1` gate.
- Credentials env se only: `LDAP_SERVER`, `LDAP_BIND_DN`, `LDAP_PASSWORD`, `LDAP_BASE_DN`; never logged.

## 5. Verification

```
python -m unittest discover -s tests -p "test_saml_real.py" -v   -> Ran 8 tests ... OK (0.2s)
python -m unittest discover -s tests -p "test_ldap_real.py" -v   -> Ran 5 tests ... OK (5.5s)
```

## 6. Limits (honest)

1. Live LDAP/IdP ke liye server + credentials chahiye (is env mein nahi).
2. SAML parser metadata XML cover karta hai — full SAML assertion/signature verification nahi.
3. LDAP search entries capped (size_limit); paging control (`paged_search`) abhi nahi.
