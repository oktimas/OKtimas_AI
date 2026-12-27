# Empire Real Integration — Progress Checkpoint

**Programme:** rows 351–760 (367 audited rows) · **Goal:** real, licensed,
tested, registered integrations (no spec scaffolds).
**Checkpoint:** 2026-12-18 · **Ledger:** `docs/EMPIRE_B3_TRUTH.md` (+ `.json`)

## Completed (351–358)

| # | Repo | Licence | Binding | Tools | Tests | Doc |
|---|---|---|---|---|---|---|
| 351 | plaid/plaid-python | MIT | official `plaid-python` (legacy surface) | 13 | 9 ✅ | `docs/REAL_INTEGRATION_351_PLAID.md` |
| 352 | truelayer (real org) | Apache-2.0 OR MIT | official `truelayer-signing` + native httpx | 15 | 10 ✅ | `docs/REAL_INTEGRATION_352_TRUELAYER.md` |
| 353 | openbankinguk | MIT (spec) | MIT OpenAPI spec + FAPI AISP/PISP client | 14 | 10 ✅ | `docs/REAL_INTEGRATION_353_OPENBANKING_UK.md` |
| 354 | saltedge | protocol facts (examples) | native v6 signed REST (RSA-SHA256) | 14 | 9 ✅ | `docs/REAL_INTEGRATION_354_SALTEDGE.md` |
| 355 | tink (row URL `tinkoff/*` was wrong org) | MIT (example facts) | native api.tink.com client | 8 | 8 ✅ | `docs/REAL_INTEGRATION_355_TINK.md` |
| 356 | yodlee | MIT (spec) | Swagger 2.0 spec + Core API v1.1 client | 13 | 9 ✅ | `docs/REAL_INTEGRATION_356_YODLEE.md` |
| 357 | mxenabled | MIT (official SDK) | official `mx-platform-python` 1.12.0 | 9 | 6 ✅ | `docs/REAL_INTEGRATION_357_MX.md` |
| 358 | finicity (Mastercard) | Apache-2.0 (spec) | OpenAPI 3 spec + native API client | 15 | 9 ✅ | `docs/REAL_INTEGRATION_358_FINICITY.md` |
| 359 | visa | MIT (official `visa/ai` facts) | X-Pay-Token HMAC + VDP client + Visa Direct push | 7 | 9 ✅ | `docs/REAL_INTEGRATION_359_VISA.md` |
| 360 | Mastercard | MIT (official signer + encryption) | OAuth1 RSA-SHA256 signer + JWE encrypt/decrypt | 6 | 7 ✅ | `docs/REAL_INTEGRATION_360_MASTERCARD.md` |
| 361 | avade/avatax (real: avadev) | Apache-2.0 (official SDK) | `avalara` SDK wrapper (tax transactions) | 6 | 5 ✅ | `docs/REAL_INTEGRATION_361_AVALARA.md` |
| 362 | taxjar/taxjar-python | MIT (facts; SDK blocked by jsonobject/py3.15) | native TaxJar v2 REST client | 10 | 5 ✅ | `docs/REAL_INTEGRATION_362_TAXJAR.md` |
| 363 | chargebee/chargebee-python | MIT (official SDK v3) | `chargebee` SDK wrapper (subs/customers/invoices) | 10 | 6 ✅ | `docs/REAL_INTEGRATION_363_CHARGEBEE.md` |
| 364 | recurly/recurly-client-python | MIT (official SDK) | `recurly` SDK wrapper (accounts/subs/invoices) | 13 | 6 ✅ | `docs/REAL_INTEGRATION_364_RECURLY.md` |
| 365 | zuora/* | MIT (`zuora-sdk` 3.23.0) | SDK wrapper + OAuth2 (accounts/heath) | 8 | 5 ✅ | `docs/REAL_INTEGRATION_365_ZUORA.md` |
| 367 | PaddleHQ/paddle-python-sdk | Apache-2.0 (official SDK) | `paddle_billing` wrapper (customers/subs/transactions) | 12 | 6 ✅ | `docs/REAL_INTEGRATION_367_PADDLE.md` |
| 368 | lmsqueezy/* | MIT (official JS SDK facts) | native REST v1 + webhook HMAC verify | 16 | 8 ✅ | `docs/REAL_INTEGRATION_368_LEMONSQUEEZY.md` |
| 369 | shopify/shopify_python_api | MIT (official SDK, archived repo) | `ShopifyAPI` wrapper (session lock) | 10 | 5 ✅ | `docs/REAL_INTEGRATION_369_SHOPIFY.md` |
| 370 | woocommerce (real: wc-api-python) | MIT (official wrapper) | `woocommerce` SDK wrapper (wc/v3) | 12 | 6 ✅ | `docs/REAL_INTEGRATION_370_WOOCOMMERCE.md` |
| 371 | bigcommerce/bigcommerce-api-python | MIT (official SDK) | `bigcommerce` SDK wrapper | 12 | 6 ✅ | `docs/REAL_INTEGRATION_371_BIGCOMMERCE.md` |
| 372 | magento/* | clean-room native REST | Magento 2 REST + admin token | 13 | 6 ✅ | `docs/REAL_INTEGRATION_372_MAGENTO.md` |
| 373 | prestashop/* | clean-room native WS | PrestaShop Web Service (JSON/XML) | 12 | 6 ✅ | `docs/REAL_INTEGRATION_373_PRESTASHOP.md` |
| 375–376 | gs1/epcis | clean-room EPCIS 2.0 + epcpy (MIT) | validator + builder + GS1 EPC parse | 7 | 10 ✅ | `docs/REAL_INTEGRATION_375_376_GS1_EPCIS.md` |
| 377 | opensanctions/opensanctions | MIT code / CC BY-NC 4.0 data | native API client + offline screening | 7 | 7 ✅ | `docs/REAL_INTEGRATION_377_OPENSANCTIONS.md` |
| 390–434 subset | CLI tools (osquery/yara/capa/trivy/grype/syft/gitleaks/trufflehog/nuclei/subfinder/amass/…) | invokes installed binaries (no code copied) | `sec_cli_integration.py` runner + wrappers | 31 | 11 ✅ | `docs/REAL_INTEGRATION_SEC_CLI.md` |
| 382–386 | MISP · OpenCTI · Yeti · TheHive · Shuffle | clean-room native REST/GraphQL clients | `soc_platforms_integration.py` | 20 | 11 ✅ | `docs/REAL_INTEGRATION_382_386_SOC_PLATFORMS.md` |
| 423 | greenbone/* (GVM/OpenVAS) | GPL-3.0 lib `python-gvm==27.12.0` | TLS GMP client (call/targets/tasks/reports/start_task) | 9 | 5 ✅ | `docs/REAL_INTEGRATION_423_GVM.md` |
| 430 | cyclonedx/cyclonedx-python-lib | Apache-2.0 official lib | SBOM build + schema validate | 4 | 6 ✅ | `docs/REAL_INTEGRATION_430_CYCLONEDX.md` |
| 431 | spdx/tools-python | Apache-2.0 official lib | SPDX parse + validate | 3 | 4 ✅ | `docs/REAL_INTEGRATION_431_SPDX.md` |
| 435–443 | Keycloak · Casdoor · SuperTokens · Kratos · Hydra · Oso · Permit · OpenFGA · SpiceDB | clean-room native clients | `iam_platforms_integration.py` | 31 | 10 ✅ | `docs/REAL_INTEGRATION_435_443_IAM_PLATFORMS.md` |
| 444–447 | SimpleSAMLphp · Shibboleth · 389 DS · OpenLDAP | clean-room SAML parser + ldap3 | `saml_integration.py`, `ldap_integration.py` | 9 | 13 ✅ | `docs/REAL_INTEGRATION_444_447_SAML_LDAP.md` |
| 448–449 | BloodHound · SharpHound | clean-room offline AD export analyzer (defensive) | `ad_analysis_integration.py` | 8 | 10 ✅ | `docs/REAL_INTEGRATION_448_449_BLOODHOUND.md` |
| 454 | Cowrie (also T-Pot logs) | clean-room offline honeypot log analyzer (defensive) | `honeypot_integration.py` | 6 | 7 ✅ | `docs/REAL_INTEGRATION_454_HONEYPOT.md` |
| 541–551 | FHIR R4 (HAPI/Microsoft/OpenEMR/OpenMRS + fhir.resources) | `fhir.resources` validation + clean-room REST client | `fhir_integration.py` | 10 | 10 ✅ | `docs/REAL_INTEGRATION_HEALTH_RESEARCH_WAVE.md` |
| 554 | pydicom | MIT official pydicom 3.0.2 (read/tags/validate/anonymize) | `pydicom_integration.py` | 5 | 6 ✅ | `docs/REAL_INTEGRATION_HEALTH_RESEARCH_WAVE.md` |
| 573–578 | OpenAlex · Crossref · DataCite · ORCID · Unpaywall · CORE | clean-room native REST clients | `research_apis_integration.py` | 11 | 8 ✅ | `docs/REAL_INTEGRATION_HEALTH_RESEARCH_WAVE.md` |
| 584–592 | Redmine · OpenProject · Taiga · Wekan · Kanboard · Zammad | clean-room native REST/JSON-RPC clients | `pm_helpdesk_integration.py` | 24 | 11 ✅ | `docs/REAL_INTEGRATION_584_592_PM_HELPDESK.md` |
| 605/608/609/613/614 | OpenCorporates · GLEIF · Companies House · World Bank · Grants.gov | clean-room native REST clients | `corp_data_integration.py` | 12 | 10 ✅ | `docs/REAL_INTEGRATION_CORP_DATA.md` |
| 620–624 | Toggl · Clockify · Harvest · Greenhouse · Lever | clean-room native REST clients | `time_jobs_integration.py` | 13 | 9 ✅ | `docs/REAL_INTEGRATION_TIME_JOBS.md` |
| 599–602 | DocuSign · Dropbox Sign · Adobe Sign · SignNow | official DocuSign/DropboxSign SDKs + clean-room REST | `esign_integration.py` | 16 | 16 ✅ | `docs/REAL_INTEGRATION_599_602_ESIGN.md` |
| 653–673 | Google Drive · Dropbox · Box · Egnyte · pCloud · ownCloud · IPFS · Arweave | official SDKs + clean-room REST | `storage_integration.py` | 28 | 11 ✅ | `docs/REAL_INTEGRATION_STORAGE.md` |
| 682–698 | Bluesky · Mastodon · Reddit · X · Telegram×3 · Discord×2 · Slack · Google Chat · Teams | official SDKs + clean-room webhooks | `social_messaging_integration.py` | 54 | 15 ✅ | `docs/REAL_INTEGRATION_682_698_SOCIAL.md` |
| 699–747 | Twilio · Vonage · Plivo · Resend · SendGrid · Mailgun · Postmark · Brevo · Mailchimp · Klaviyo · FCM · OneSignal · Gotify · Courier · Knock · Zendesk · Freshdesk · Help Scout · Gorgias · Intercom · Telnyx · Bandwidth · Sinch · SignalWire · RingCentral · SMTP | official SDKs + clean-room REST | `email_sms_integration.py` | 54 | 20 ✅ | `docs/REAL_INTEGRATION_699_747_EMAIL_SMS.md` |
| 475–488 | web3.py (clean-room JSON-RPC/ABI) · solana-py/solders · bitcoinrpc/python-bitcoinlib · Chainlink | clean-room Ethereum JSON-RPC + ABI + pycryptodome keccak; Solana RPC + solders; Bitcoin RPC + Base58Check/Bech32; DeFi reads (ERC-20/ENS/Uniswap/Aave/Compound) | `web3_integration.py` | 44 | 15 ✅ | `docs/REAL_INTEGRATION_WEB3_WAVE.md` |
| 387–463 | Velociraptor · GRR · Wazuh · Security Onion · Cuckoo · Timesketch · Cortex · SpiderFoot · DefectDojo · Faraday · FOSSology · Elastic detection rules | clean-room REST + offline YAML parser | `soc_dfir_platforms_integration.py` | 41 | 14 ✅ | `docs/REAL_INTEGRATION_SOC_DFIR_PLATFORMS.md` |
| 594–760 | ESCO · O*NET · Affinda · Jobber · BambooHR · Gusto · Deel · Remote · Rippling · Expensify · Ramp · Brex · Pleo · Spendesk · Coupa · Tradeshift · Taulia · OpenOwnership · UNGM · LimeSurvey · SurveyJS · Kobo · Enketo · SES · Customer.io · Iterable · Braze · Airship · CleverTap · MoEngage · WebEngage · Aircall · Dialpad · Genesys · Amazon Connect · VICIdial | clean-room REST builders + boto3 SES/Connect + offline SurveyJS validator | `enterprise_apis_integration.py` | 40 | 18 ✅ | `docs/REAL_INTEGRATION_ENTERPRISE_APIS.md` |
| 543–572 | CDS Hooks · pynetdicom (C-ECHO) · Orthanc · SimpleITK · HL7 v2 parser · Mirth · Snowstorm · UMLS · RxNorm · LOINC · openFDA · ClinicalTrials · GNU Health/HospitalRun/Bahmni/VistA | clean-room REST + real HL7 v2 parser + pynetdicom + SimpleITK | `health_apis_integration.py` | 32 | 16 ✅ | `docs/REAL_INTEGRATION_HEALTH_APIS.md` |
| 650–760 | Sia · Storj · Filecoin · Swarm · Bundlr · Ceramic · Lens · Farcaster · Nostr · DocuWare · M-Files · SharePoint · Resilio · Kustomer · Gladly · Vikunja · Focalboard · osTicket · GoAutoDial · OpenSIPS · Yate · NICE · Five9 · Nextiva · 8x8 · Calabrio | clean-room builders + boto3 Storj | `dstorage_vendor_integration.py` | 24 | 16 ✅ | `docs/REAL_INTEGRATION_DSTORAGE_VENDORS.md` |

**Ledger (measured 2026-12-23 15:30):**
real_binding **156 / 367** · native_logic 8 · shallow 27 · missing 176.

**Storage note (2026-12-23):** T: drive (1 TB TeraBox with OKTIMAS_REPOS/SNAPSHOTS/TARBALLS)
was mounted earlier in the session then disconnected — re-check before using. Workspace
code lives in `OKTIMAS_AI`; heavy clones go to `T:\OKTIMAS_REPOS` when mounted.

## Rules used per repo

1. License check first (GitHub API / repo LICENSE / PyPI). No licence or
   incompatible => refuse copying; protocol facts only if public.
2. Real binding: official package, official spec, or verified native client —
   no fabricated endpoints.
3. Register in `brain/tool_registry.py` (lazy wrappers; `TOOLS.setdefault`).
4. Offline tests (no network); guards for credentials + Tier 3 gates.
5. Pin deps in `requirements.txt` with notes (e.g. `--no-deps` cases).
6. Doc in `docs/REAL_INTEGRATION_<num>_<name>.md` with attribution + limits.
7. Ledger refresh: `python scripts/audit_b3_truth.py` (org-only rows need
   `_ORG_ALIASES` entries in the audit script).

## Safety policy (active)

- Sandbox defaults everywhere; production requires `<X>_ALLOW_LIVE=1` (Tier 3).
- Money movement (payments/transfers) additionally requires
  `<X>_ALLOW_PAYMENTS=1`; write/mutation APIs require `<X>_ALLOW_WRITE=1`.
- Secrets only from OS env; never logged/returned.
- Offensive-security rows: defensive/analysis capability only (no weaponised
  execution), per AGENTS.md safety rails.

## Storage / environment notes

- C: workspace (project code) — keep free; D: avoid.
- F: USB nearly full (0.48 GB free at checkpoint); G:/T: Google Drive ~15 GB.
- Heavy clones on demand only; specs small enough for workspace.
- Environment: Python 3.15, pydantic 2.x; MX SDK uses pydantic-v1 style
  (warnings only). Shared pins restored (httpx 0.28.1, python-dateutil 2.9.0.post0).
- Full suite regression: NOT yet re-run after session restarts; run with
  `python scripts/run_tests.py` when memory headroom available.

## Next

- SOC platforms: #382 MISP, #383 OpenCTI, #384 Yeti, #385 TheHive, #386 Shuffle
  (clean-room REST/GraphQL clients; existing scaffold tools `misp`, `opencti` etc. ko
  chhede bina naye `*_api_*` tool names).
- #421 DefectDojo, #422 Faraday, #423 GVM — platform API clients.
- #430 CycloneDX, #431 SPDX — Python libs (install + wrap).
- #435+ IAM wave: Keycloak, Casdoor, SuperTokens, Ory Kratos/Hydra, Oso, Permit.io,
  OpenFGA, SpiceDB, SimpleSAMLphp, Shibboleth, 389 DS, OpenLDAP…
- #448+ red-team/AD tools (defensive/analysis only per safety policy).
- #475+ web3, #541+ health, #584+ PM/survey/esign, #608+ corp data, #620+ HR/finance,
  #653+ storage, #683+ social/chat, #699+ SMS/email, #737+ contact center.
- Remaining security rows: wazuh (#391), security onion (#392), velociraptor (#388),
  GRR (#389), DFIR ORC (#387), cuckoo (#400), autopsy (#401), rekall (#404),
  timesketch (#406), cortex (#407), spiderfoot (#408), recon-ng (#411), GHunt (#414),
  WhatsMyName (#415), fossology (#432).
- Full suite regression (`python scripts/run_tests.py`) jab memory headroom ho.
