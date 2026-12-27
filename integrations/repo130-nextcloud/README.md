# Repo #130 — Nextcloud Server native integration

- Upstream `nextcloud/server`: <https://github.com/nextcloud/server>, Nextcloud GmbH + contributors; reviewed `43db0d067b976c4861fd97f7d2b9da1df9b61542`.
- **AGPL-3.0-or-later**; original `COPYING` retained `COPYING.nextcloud`, no upstream source copied. Separate Nextcloud service. AGPL obligations including source offer for modified network-accessible versions and third-party apps/licenses remain; OKTIMAS MIT is not a relicensing claim. No Nextcloud Enterprise/commercial feature is claimed.
- Nextcloud PHP ^8.3 + extensions + Composer; apps/submodules optional per upstream. **No PHP/Composer/Docker/real Nextcloud runtime available here; live runtime not tested.** No automatic server installation or network exposure.
- Native tools `repo130_nextcloud_request`, `repo130_nextcloud_info`.

Safe `request_nextcloud` supports `GET/POST/PUT/PATCH/DELETE`, `PROPFIND/REPORT/PROPPATCH/MKCOL/MKCALENDAR`, arbitrary **server-relative app/API/DAV paths**, body, content type, Depth, `OCS-APIRequest`, `auth_mode=none/basic/bearer`, optional Basic username + app-password, Bearer token, bounded body/time/response. No arbitrary headers, OCC/admin calls, TLS disabling, URL credentials, host/path injection, output secrets, external data leakage. **Loopback only by default; remote requires `allow_remote=true` + HTTPS; no unknown network. PUT/POST/PATCH/DELETE/PROPPATCH/etc require explicit caller approval.** Basic uses app passwords, not account master password whenever possible. Nextcloud itself must enforce permissions, auth, CSRF, rate limits, trusted domains, app-level policy, TLS and secret storage.

## Verification

`python -m unittest tests.test_repo130_nextcloud -v`; real loopback test + remote/no-secret/no-injection checks; no claim of full Nextcloud PHP runtime or app ecosystem verification. Upstream Nextcloud is required for real end-to-end use.
