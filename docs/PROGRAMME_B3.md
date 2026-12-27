# Programme B3 — fintech / security / web3 / health / vendor APIs (rows 351–760)

**List:** user table rows 351–760 (2026-12-09) · **Seed:** `brain/data/programme_b3_seed.txt`
**Specs:** `brain/data/programme_b3_specs.json` · **Engine:** `brain/programme_b2.py` (multi-batch)
**Tests:** `tests/test_programme_b3.py` · **Tools:** `b3_<slug>`, `b3_status`, `b3_route`
**Ledger:** `docs/PROGRAMME_B3_LEDGER.md` (+ `.json`)

---

## 1. Natija (measured)

| | |
|---|---|
| Rows in the list | **367** (351–760 ke beech jo rows blank/closed thin woh skip) |
| Naye integrate (active) | **142** |
| Pehle se integrated (duplicates) | **225** — 223 `empire_550`, 1 existing, 1 repeat |
| Ops assigned | **447** |
| Ops audit (real inputs) | **447 / 447 = 100%** |
| b3 tools | **144** (+ `b3_status`, `b3_route`) |

Aap ka shak sahi tha: list ka bara hissa **pehle se OKTIMAS mein maujood** tha
(plaid, taxjar, chargebee, recurly, shopify, misp, wazuh, keycloak, trivy,
opensanctions, gs1/epcis, …) — woh duplicate mark hue, naye tools nahi bane.

## 2. Domain → native ops

| Domain | Native ops |
|---|---|
| banking | ledger_balance, reconciliation, fx_convert, iso20022_plan |
| billing | tax_calc, billing_meter, invoice_plan, ledger_balance |
| ecommerce | catalog_audit, invoice_plan, funnel_analysis |
| aml / sanctions | sanctions_match, entity_risk_score, transaction_monitor, constraints |
| soc | detection_plan, alert_plan, rule_map, report |
| dfir | timeline_merge, log_parse, ioc_extract, report |
| malware | capa_plan, detonation_plan, vuln_match, report |
| netsec | dns_plan, egress_policy, tls_plan, detection_plan |
| recon | asset_enum_plan, discover, footprint_plan, report |
| appsec | sast_scan, finding_triage, secret_scan, report |
| sbom | sbom_plan, library_scan, unused_dep |
| iam | rbac_check, sso_plan, policy_gate, audit_report |
| ldap | graph_extract, path_analysis, constraints |
| honeypot | detection_plan, alert_plan, report |
| phishing | engagement_plan, funnel_analysis, report |
| redteam | attack_map, detection_plan, report |
| web3 | wallet_plan, chain_tx_plan, gas_plan |
| defi | swap_quote, risk_metrics, backtest_stats |
| health (FHIR/HL7) | fhir_check, hl7_parse, constraints, report |
| dicom | dicom_plan, qc_thresholds, report |
| research | doi_normalize, citation_parse, rank |
| pm | plan, dag, routine |
| esign | contract_audit, prose_lint, constraints |
| govproc | contract_plan, sla_breach, report |
| hrpay | roster_plan, gradebook_policy, tax_calc |
| expense | invoice_plan, reconciliation, ledger_balance |
| storage | archive_plan, backup_plan, retention_policy |
| dstorage | storage_chain_plan, repro_build_plan, archive_plan |
| social | engagement_plan, funnel_analysis, report |
| messaging | event_plan, routine, report |
| voice | voice_assistant_plan, delivery_plan, report |
| support | sla_breach, funnel_analysis, report |
| email | funnel_analysis, prompt_score, report |

## 3. Kaise call karo

```python
TOOLS["b3_status"]["func"]()                     # counts + link/licence truth
TOOLS["b3_route"]["func"](task="estimate gas for a wallet transaction", k=3)
TOOLS["b3_aave_aave_v3_core"]["func"](op="risk_metrics", positions=[...])
TOOLS["b3_aave_aave_v3_core"]["func"]()          # worked demo, no argument error
```

## 4. Safety
- Koi upstream code copy nahi (clean-room ops); licenses sirf attribution.
- AGPL rows (3) ke liye code copy nahi — sirf ideas/ops.
- Sab ops deterministic + offline; koi network/payment/render nahi.
- Duplicates register nahi hote.

## 4b. Link + licence truth (measured)

| | |
|---|---|
| Org-only rows (github.com/<org>) | **109** live org pages |
| Real repos live | **14** |
| Missing (404) | **19** |
| Unke liye candidate mila (name + org search) | **15** |
| Candidate verified live | **15 / 15** |
| Licences verified (real repos) | **12** — MIT 4, AGPL-3.0 3, LGPL 2, GPL-3.0 2, Apache-2.0 1 |

Org rows ka licence nahi hota (repo hi nahi) — woh `org (no repo licence)` mark hain.

## 5. Limits (honest)
1. **Org-only rows** (`saltedge/*`, `visa/*` …) mein repo diya hi nahi gaya — org page
   check hota hai, licence nahi milta; ops assigned phir bhi hain (domain-level capability).
2. Dead links ledger mein saaf dikhte hain; unhe "cloned" nahi kaha jata.
3. Upstream code copy nahi hua, is liye har repo ki *exact* API surface nahi hai —
   domain ops native hain (jaise 550 programme mein).
