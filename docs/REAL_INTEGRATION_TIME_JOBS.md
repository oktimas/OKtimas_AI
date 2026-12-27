# Real Integration #620–#624 — Time Tracking & Job Boards

**Date:** 2026-12-21 · **Status:** ✅ clean-room native REST clients, tests green
**Module:** `brain/time_jobs_integration.py` · **Tests:** `tests/test_time_jobs_real.py`

---

## 1. Covered rows

| Row | Platform | Base URL | Auth |
|---|---|---|---|
| 620 | Toggl | `https://api.toggl.com/api/v9` | HTTP Basic (`TOGGL_API_TOKEN` : `api_token`) |
| 621 | Clockify | `https://api.clockify.me/api/v1` | `X-Api-Key` (`CLOCKIFY_API_KEY`) |
| 622 | Harvest | `https://api.harvestapp.com/v2` | Bearer + `Harvest-Account-Id` (`HARVEST_ACCESS_TOKEN`, `HARVEST_ACCOUNT_ID`) |
| 623 | Greenhouse (boards) | `https://boards-api.greenhouse.io/v1` | public (`GREENHOUSE_BOARD_TOKEN`) |
| 624 | Lever (postings) | `https://api.lever.co/v0` | public (`LEVER_SITE`) |

## 2. Capabilities

`time_jobs_build_request(platform, path, params)` — pure offline builder.
- Time: `toggl_me`, `toggl_workspaces`, `toggl_projects(workspace_id)`;
  `clockify_user`, `clockify_workspaces`, `clockify_projects(workspace_id)`;
  `harvest_me`, `harvest_projects`, `harvest_time_entries(from, to)`.
- Jobs: `greenhouse_jobs(board_token)`, `greenhouse_job(board_token, job_id)`, `lever_postings(site, limit)`.

## 3. Verification

```
python -m unittest discover -s tests -p "test_time_jobs_real.py" -v
-> Ran 9 tests ... OK (3.5s)
```
Covers: Toggl Basic auth shape, Clockify header, Harvest dual headers,
Greenhouse/Lever public URLs, missing-token guards, input guards.

## 4. Limits (honest)

1. Live calls ke liye tokens/board site chahiye — is env mein live calls test nahi hue.
2. Toggl API v9 legacy endpoint hai (v1 reports/me endpoints bhi exist karte hain).
3. Greenhouse/Lever sirf public job board endpoints cover kiye; authenticated ATS endpoints nahi.
