# Real Integration — Enterprise APIs Wave (HR · Finance · Procurement · Marketing · Contact-Center)

**Date:** 2026-12-23 · **Status:** ✅ clean-room REST builders + boto3 SES/Connect + SurveyJS validator, tests green
**Module:** `brain/enterprise_apis_integration.py` · **Tests:** `tests/test_enterprise_apis_real.py`

---

## 1. Covered rows

| Rows | Services | Binding |
|---|---|---|
| 616 | ESCO (EU skills taxonomy) | public REST `ec.europa.eu/esco/api` |
| 617 | O*NET | REST `services.onetcenter.org/ws` (Basic) |
| 619 | Affinda | REST `api.affinda.com/v3` (Bearer) |
| 626 | Jobber | GraphQL `api.getjobber.com/api/graphql` (Bearer) |
| 627 | BambooHR | REST `api.bamboohr.com/api/groups/{company}` (Basic key:x) |
| 628 | Gusto | REST `api.gusto.com/v1` / sandbox `api.gusto-demo.com/v1` (Bearer) |
| 629 | Deel | REST `api.letsdeel.com/rest/v2` (Bearer) |
| 630 | Remote | REST `gateway.remote.com/v1` (Bearer) |
| 631 | Rippling | REST `rest.ripplingapis.com` (Bearer) |
| 632 | Expensify | `www.expensify.com/api` (authToken form POST) |
| 633 | Ramp | REST `api.ramp.com/developer/v1` (Bearer) |
| 634 | Brex | REST `platform.brexapis.com/v2` (Bearer) |
| 635 | Pleo | REST `external.api.pleo.io/v1` (Bearer) |
| 636 | Spendesk | REST `public-api.spendesk.com/v1` (Bearer) |
| 640 | Coupa | REST `{instance}.coupahost.com/api` (Bearer) |
| 646 | Tradeshift | REST `api.tradeshift.com/tradeshift/rest/external` (Bearer) |
| 647 | Taulia | REST `api.taulia.com` (Bearer) |
| 610 | OpenOwnership | REST `api.openownership.org/v0.2` (api_key) |
| 612 | UNGM | POST `ungm.org/Public/Notice/Search` |
| 594 | LimeSurvey | JSON-RPC RemoteControl `{base}/index.php/admin/remotecontrol` |
| 596 | SurveyJS | **offline survey JSON validator** (pages/elements/choices/panels) |
| 597 | KoboToolbox | REST `{url}/api/v2` (Token auth) |
| 598 | Enketo | REST `{url}/api/v2` (Bearer) |
| 719 | Amazon SES | **boto3** `ses` (`list_identities`, `send_email` write-gated) |
| 723 | Customer.io | REST `api.customer.io/v1` (Bearer) |
| 724 | Iterable | REST `api.iterable.com/api` (`Api-Key`) |
| 725 | Braze | REST `{BRAZE_REST_ENDPOINT}` (Bearer) |
| 726 | Airship | REST `go.urbanairship.com/api` (Basic) |
| 727 | CleverTap | REST `api.clevertap.com/1` (X-CleverTap headers) |
| 728 | MoEngage | REST `api-01.moengage.com/v1` (Basic) |
| 729 | WebEngage | REST `api.webengage.com/v1/accounts/{license}` (Bearer) |
| 737 | Aircall | REST `api.aircall.io/v1` (Basic) |
| 739 | Dialpad | REST `dialpad.com/api/v2` (Bearer) |
| 756 | Genesys Cloud | REST `api.{region}/api/v2` (Bearer) |
| 757 | Amazon Connect | **boto3** `connect` (`list_instances`, `list_queues`) |
| 749 | VICIdial | `non_agent_api.php` (`user`/`pass`/`function=agent_status`) |

Not covered in this wave (honest): #603 GlobalLeaks / #604 SecureDrop (whistleblower platforms),
#618 pyresparser (nltk/spacy-heavy; resume parsing covered via Affinda), #625 OpenCATS (PHP app),
#641 SAP Ariba, #642–#644 Jaggaer/Ivalua/GEP, #648 Basware, #750 GoAutoDial, #754 OpenSIPS,
#755 Yate, #758 Five9, #759 NICE CXone, #760 Calabrio, #740 Nextiva, #741 8x8 (vendor-specific auth/legacy).

## 2. Safety

- Sandbox default (`ENTERPRISE_ENV`); production `ENTERPRISE_ENV=production` + `ENTERPRISE_ALLOW_LIVE=1` (Tier 3).
- POST/PUT/DELETE require `ENTERPRISE_ALLOW_WRITE=1`; SES `send_email` write-gated.
- Secrets only from env; never logged. Tests offline: builders, SurveyJS validator, gates, boto creds guard.

## 3. Verification

```
python -m unittest discover -s tests -p "test_enterprise_apis_real.py" -v
-> Ran 18 tests ... OK
```

## 4. Limits (honest)

1. Live calls ke liye each service ke creds/keys chahiye (is env mein nahi).
2. GraphQL (Jobber), SOAP/legacy (Five9, NICE), and vendor-specific auth flows abhi builder-level hain.
3. boto3 calls ke liye AWS credentials + region chahiye.
