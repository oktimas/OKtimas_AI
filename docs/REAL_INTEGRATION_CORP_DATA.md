# Real Integration #605/#608/#609/#613/#614 — Open Corporate / Government Data APIs

**Date:** 2026-12-21 · **Status:** ✅ clean-room native REST clients, tests green
**Module:** `brain/corp_data_integration.py` · **Tests:** `tests/test_corp_data_real.py`

---

## 1. Covered rows

| Row | Source | Base URL | Auth |
|---|---|---|---|
| 605 | OpenCorporates | `https://api.opencorporates.com/v0.4` | optional `api_token` query (`OPENCORPORATES_API_TOKEN`) |
| 608 | GLEIF (LEI) | `https://api.gleif.org/api/v1` | none (public) |
| 609 | Companies House (UK) | `https://api.company-information.service.gov.uk` | HTTP Basic (`COMPANIES_HOUSE_API_KEY` : blank) |
| 613 | World Bank data | `https://api.worldbank.org/v2` | none (public) |
| 614 | Grants.gov | `https://api.grants.gov/v1` | none (public POST `search2`) |

## 2. Capabilities

`corp_build_request(source, path, params, body, method)` — pure offline builder
(URL, headers, Basic auth tuple, JSON body). Per-source helpers:
- `opencorporates_search_companies(q, per_page)`, `opencorporates_get_company(jurisdiction, number)`
- `gleif_search_lei(q, page_size)`, `gleif_get_lei(lei)`
- `companieshouse_search(q, items_per_page)`, `companieshouse_get_company(number)`, `companieshouse_get_officers(number)`
- `worldbank_indicator(country, indicator, per_page)`, `worldbank_countries()`
- `grantsgov_search(keyword, rows, opp_statuses)` (POST JSON)

## 3. Verification

```
python -m unittest discover -s tests -p "test_corp_data_real.py" -v
-> Ran 10 tests ... OK (3.5s)
```
Covers: URL/param encoding (GLEIF bracket filters), OpenCorporates token query,
Companies House Basic auth + missing-key guard, World Bank path, Grants.gov POST body, input guards.

## 4. Limits (honest)

1. Live calls ke liye internet + (Companies House ke liye) API key chahiye — is env mein live calls test nahi hue.
2. World Bank row (#613) originally procurement org thi; module public World Bank **data API** deta hai (same org, verified endpoint).
3. Grants.gov API version `v1/search2` public docs par based hai.
4. OpenCorporates API token optional hai par rate limits ke liye recommended.
