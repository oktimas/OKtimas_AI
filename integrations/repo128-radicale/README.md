# Repo #128 — Radicale native localhost integration

- Upstream: <https://github.com/Kozea/Radicale>.
- Reviewed source commit `43ac51d1e8f49f5cb7cfba9db20f43c1ee39f3dc`; package `Radicale==3.9.3`.
- License **GPL-3.0-or-later**; original `COPYING.md` retained as `COPYING.radicale`. No upstream source is copied. OKTIMAS remains MIT, but a combined/redistributed bundle must honor GPLv3 for the Radicale portion; separate-process local use does not make upstream relicensed. Install optional `oktimas[radicale]`. `Radicale==3.9.3`, `passlib==1.9.6`, `vobject==0.9.10` are pinned in `pyproject.toml` + `requirements.lock.txt`; `defusedxml==0.7.1` is already required. Python source is obtained from upstream package, not vendored.
- CalDAV + CardDAV + HTTP, events/todos/journal, contacts, local filesystem storage. Native tools `repo128_radicale_start`, `repo128_radicale_status`, `repo128_radicale_request`, `repo128_radicale_stop`, `repo128_radicale_info`.

## Safe local use

`repo128_radicale_start(storage_dir, port=null, timeout_seconds=20)` starts `python -m radicale --config ...`, **127.0.0.1 only**, `auth=none`, no remote network, no secrets in generated config, no shell. Only local trusted clients should access. `storage_dir` is created; service runtime files use a sibling `.oktimas-radicale-*`; logs/storage aren't deleted. `port` defaults to a free local port. `stop` terminates only owned child; no persistent data deletion. `atexit` best-effort stop. `request` permits bounded `GET/PROPFIND/REPORT/PUT/DELETE/MKCALENDAR/MKCOL/PROPPATCH`, local absolute paths no `..`, no query/host injection, limited body/time/response, safe headers; no external URL. **PUT/DELETE are actual local data changes**, callers need explicit approval under OKTIMAS policy. No auto-reply/sending elsewhere.

Full upstream auth/TLS/rights/plugins/sharing/hardening remain available in upstream Radicale config; this native safe profile intentionally defaults no-auth localhost and a loopback-only local `rights=from_file` profile granting the local anonymous user `RWrw`, not production remote exposure. Real service test does not claim all CalDAV/CardDAV conformance suites passed.

## Verification

`python -m unittest tests.test_repo128_radicale -v`; actual local server + PROPFIND + CalDAV PUT/GET/DELETE on temp storage + safe no-remote + stop; no external account.
