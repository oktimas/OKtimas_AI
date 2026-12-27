# Repo #129 — Baïkal native localhost integration

- Upstream `sabre-io/Baikal`: <https://github.com/sabre-io/Baikal>; reviewed `ff3fa4ce57e6628e0101d1e5a30e7e5137cf51ac`.
- Baïkal `sabre/baikal`, PHP ^8.2 + SabreDAV + SQLite/MySQL; **GPL-3.0-only**, original license retained `LICENSE.baikal`, no upstream source copied. Combined redistribution must honor GPLv3; OKTIMAS MIT isn't a relicensing claim.
- Upstream local test runner requires PHP + Composer and `php -S 127.0.0.1:8000 -t .`, endpoint `http://127.0.0.1:8000/html/`. No PHP/Composer/Docker is available in this OKTIMAS environment; **real Baikal runtime was not tested**, no pretend success.
- Native tools `repo129_baikal_request`, `repo129_baikal_info`.

Provide `base_url`, `method`, `path`, optional `body`, `content_type`, `depth`, `username`, `password`, `timeout_seconds`, `max_response_bytes`. `GET/PROPFIND/REPORT/PUT/DELETE/MKCALENDAR/MKCOL/PROPPATCH`. Base URL **loopback only**, no credentials in URL, no remote hosts, no query/host injection, no `..`, bounded body/time/response. Credentials aren't returned. **PUT/DELETE are real changes to a trusted local Baikal service; explicit caller approval required.** No automatic PHP, Docker, service exposure, data transfer or user authentication bypass. Run Baikal safely with loopback + TLS-as-needed + its own admin/auth/rights/HTTPS hardening; this adapter does not replace Baikal security.

## Verification

`python -m unittest tests.test_repo129_baikal -v`; real local test HTTP server checks request routing/safe rejection, not full Baikal conformance. Upstream PHP service itself remains an explicit prerequisite.
