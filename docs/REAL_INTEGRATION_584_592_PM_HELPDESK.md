# Real Integration #584–#592 — PM / Helpdesk Platforms

**Date:** 2026-12-21 · **Status:** ✅ clean-room native clients, tests green
**Module:** `brain/pm_helpdesk_integration.py` · **Tests:** `tests/test_pm_helpdesk_real.py`

---

## 1. Sach / reality check

Pehle ke `redmine_integration.py`, `openproject_integration.py`, `wekan_integration.py`,
`kanboard_integration.py`, `zammad_integration.py` chhote shallow modules the (2.4KB,
no HTTP). Ab clean-room native REST clients:

| Row | Platform | Auth | Endpoints |
|---|---|---|---|
| 584 | Redmine | `X-Redmine-API-Key` | `/issues.json`, `/issues/{id}.json`, `/projects.json`, `/users/current.json`, POST `/issues.json` |
| 585 | OpenProject | Basic `apikey:<key>` | `/api/v3/projects`, `/api/v3/work_packages`, `/{id}` |
| 586 | Taiga | Bearer | `/api/v1/projects`, `/api/v1/user`, `/api/v1/userstories` |
| 587 | Wekan | Bearer | `/api/boards`, `/api/users/me`, `/api/boards/{id}/lists` |
| 589 | Kanboard | JSON-RPC `/jsonrpc.php` (Basic user:token) | `getAllProjects`, `getBoard` |
| 592 | Zammad | `Token token=<key>` | `/api/v1/tickets`, `/{id}`, `/api/v1/users/me`, POST ticket |

## 2. Safety

- Sandbox default (`PM_ENV`); production `PM_ENV=production` + `PM_ALLOW_LIVE=1` (Tier 3).
- Writes `PM_ALLOW_WRITE=1` (Redmine create issue, Zammad create ticket, Kanboard write RPC).
- Secrets env se only; never logged. Tests offline (builder + gates).

## 3. Verification

```
python -m unittest discover -s tests -p "test_pm_helpdesk_real.py" -v
-> Ran 11 tests ... OK (1.9s)
```

## 4. Limits (honest)

1. Live calls ke liye platform URL + API token chahiye (is env mein nahi).
2. Taiga `TAIGA_URL` caller de (e.g. `https://api.taiga.io` ya self-hosted).
3. osTicket (#591) aur Focalboard (#590) abhi cover nahi — XML/alternate API shapes.
4. Kanboard username default `jsonrpc` (Kanboard's standard API user); override `KANBOARD_USERNAME`.
