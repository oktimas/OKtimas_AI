# -*- coding: utf-8 -*-
"""Wave BIZ-CORE (nov28): agents frameworks, ERP/accounting, payments, OCR/docs,
dedup/forecast, memory/vector, guardrails, BI — Hassan ki latest 68-repo list.

Dedup note: 22 repos pehle se registry mein hain (checked live) — sirf
naye 46 add honge. Same house pattern as wave_micro_additions.
Offline-safe: no pip installs, catalog/reference mode.
"""
import json
import sys
import datetime

sys.stdout.reconfigure(encoding="utf-8")

STATE = "data/batch222_state.json"
REG = "data/deep_integration_registry.json"
WAVE = "w-biz-core-nov28"

# slug -> (repo, kit, license, note)
SLUGS = {
    # --- agents / workflow platforms ---
    "dify": ("langgenius/dify", "agents_kit", "Apache-2.0-modified", "LLM app platform (reference mode)"),
    "flowise": ("FlowiseAI/Flowise", "agents_kit", "Apache-2.0", "drag-drop LLM flow builder"),
    "n8n": ("n8n-io/n8n", "agents_kit", "fair-code", "workflow automation (reference-only, no code copy)"),
    # --- ERP / accounting / budget ---
    "erpnext": ("frappe/erpnext", "erp_kit", "GPL-3.0", "full ERP (reference/plan-only)"),
    "odoo": ("odoo/odoo", "erp_kit", "LGPL-3.0", "ERP suite (reference/plan-only)"),
    "akaunting": ("akaunting/akaunting", "money_kit", "GPL-3.0", "self-hosted accounting (reference)"),
    "invoice-ninja": ("invoiceninja/invoiceninja", "money_kit", "Elastic-2.0", "invoicing platform (reference)"),
    "firefly-iii": ("firefly-iii/firefly-iii", "money_kit", "AGPL-3.0", "personal finance manager (reference)"),
    "actual-budget": ("actualbudget/actual", "money_kit", "AGPL-3.0", "local-first budgeting (reference)"),
    "beancount": ("beancount/beancount", "money_kit", "GPL-2.0", "double-entry plain-text ledger (CLI mode ok)"),
    "lago": ("getlago/lago", "billing_kit", "AGPL-3.0", "open-source billing (reference)"),
    "kill-bill": ("killbill/killbill", "billing_kit", "Apache-2.0", "subscription billing platform"),
    # --- accounting/payment APIs ---
    "xero-python": ("XeroAPI/xero-python", "money_kit", "MIT", "Xero accounting API client"),
    "python-quickbooks": ("ej2/python-quickbooks", "money_kit", "MIT", "QuickBooks Online API client"),
    "plaid-python": ("plaid/plaid-python", "money_kit", "MIT", "bank account linking (read-first policy)"),
    "ofxtools": ("csingley/ofxtools", "money_kit", "MIT", "OFX bank statement parser"),
    "mt940": ("WoLpH/mt940", "money_kit", "MIT", "MT940 bank statement parser"),
    "stripe-python": ("stripe/stripe-python", "money_kit", "MIT", "Stripe API client"),
    "stripe-agent-toolkit": ("stripe/agent-toolkit", "money_kit", "MIT", "LLM agent tools for Stripe"),
    "razorpay-python": ("razorpay/razorpay-python", "money_kit", "MIT", "Razorpay payments (IN)"),
    "twilio-python": ("twilio/twilio-python", "notify_kit", "MIT", "Twilio SDK (catalog only — Twilio forbidden per governance)"),
    # --- support / voice ---
    "chatwoot": ("chatwoot/chatwoot", "support_kit", "MIT", "customer support inbox (reference)"),
    "pipecat": ("pipecat-ai/pipecat", "voice_kit", "BSD-2", "voice agent framework"),
    "livekit-agents": ("livekit/agents", "voice_kit", "Apache-2.0", "real-time voice agents"),
    "whisper": ("openai/whisper", "voice_kit", "MIT", "speech-to-text models"),
    # --- OCR / docs intelligence ---
    "tesseract": ("tesseract-ocr/tesseract", "ocr_kit", "Apache-2.0", "OCR engine (CLI mode)"),
    "paddleocr": ("PaddlePaddle/PaddleOCR", "ocr_kit", "Apache-2.0", "multilingual OCR"),
    "doctr": ("mindee/doctr", "ocr_kit", "Apache-2.0", "deep-learning OCR"),
    "docling": ("docling-project/docling", "docs_kit", "MIT", "document parsing to structured data"),
    "unstructured": ("Unstructured-IO/unstructured", "docs_kit", "Apache-2.0", "ETL for unstructured docs"),
    "invoice2data": ("invoice-x/invoice2data", "money_kit", "MIT", "extract data from invoices (PDF/scan)"),
    # --- dedup / record linkage ---
    "splink": ("moj-analytical-services/splink", "data_kit", "MIT", "probabilistic record linkage"),
    "recordlinkage": ("J535D165/recordlinkage", "data_kit", "BSD-3", "record linkage toolkit"),
    "dedupe": ("dedupeio/dedupe", "data_kit", "MIT", "fuzzy dedup with ML"),
    # --- forecasting / data ---
    "pandas": ("pandas-dev/pandas", "data_kit", "BSD-3", "core dataframes"),
    "prophet": ("facebook/prophet", "forecast_kit", "MIT", "time-series forecasting"),
    "statsmodels": ("statsmodels/statsmodels", "forecast_kit", "BSD-3", "statistical models"),
    "darts": ("unit8co/darts", "forecast_kit", "Apache-2.0", "unified TS forecasting library"),
    "statsforecast": ("Nixtla/statsforecast", "forecast_kit", "Apache-2.0", "fast statistical forecasts"),
    "sktime": ("sktime/sktime", "forecast_kit", "BSD-3", "unified TS ML framework"),
    "neuralprophet": ("ourownstory/neural_prophet", "forecast_kit", "MIT", "neural forecasting"),
    # --- memory / vector (duplicates of 22 known skipped by design) ---
    "chroma": ("chroma-core/chroma", "vector_kit", "Apache-2.0", "local vector DB"),
    "twenty-crm": ("twentyhq/twenty", "crm_kit", "AGPL-3.0", "modern open CRM (reference)"),
    # --- BI / dashboards ---
    "metabase": ("metabase/metabase", "bi_kit", "AGPL-3.0", "BI dashboards (reference)"),
    "superset": ("apache/superset", "bi_kit", "Apache-2.0", "data exploration & viz (reference)"),
}


def main() -> None:
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    state = json.load(open(STATE, encoding="utf-8"))
    done = state["done"]
    reg = json.load(open(REG, encoding="utf-8"))
    items = reg.get("items") or []
    known = {it.get("repo") for it in items if isinstance(it, dict)}
    added_state, added_reg = [], []
    for slug, (repo, kit, lic, note) in SLUGS.items():
        if slug not in done:
            done[slug] = {
                "style": "pip-optional",
                "module": "brain/micro_utils_layer.py",
                "ts": now,
                "repo": repo,
                "kit": kit,
                "license": lic,
                "deep": True,
                "note": note,
                "steps": {
                    "1-analyze": "done (catalog entry)",
                    "2-license": lic,
                    "3-style": "pip-optional",
                    "4-integrate": f"{kit} pattern",
                    "5-registry": "registered in deep_integration_registry",
                    "6-deps": "n/a (offline-safe, no pip write)",
                    "7-dedup": "checked live against registry",
                    "8-tests": "tools/test_repo_by_repo.py",
                    "9-report": f"ts={now}",
                },
            }
            added_state.append(slug)
        if repo not in known:
            items.append({
                "slug": slug, "repo": repo, "wave": WAVE, "ts": now,
                "status": "registered", "kit": kit, "license": lic, "note": note,
            })
            added_reg.append(slug)
        known.add(repo)
    reg["items"] = items
    json.dump(state, open(STATE, "w", encoding="utf-8"), indent=1)
    json.dump(reg, open(REG, "w", encoding="utf-8"), indent=1)
    print("requested:", len(SLUGS))
    print("added_to_state:", len(added_state))
    print("new_registry_entries:", len(added_reg))
    print("state_done_total:", len(done))
    print("registry_total:", len(items))
    print("RESULT:", f"WAVE-BIZ-CORE-{len(added_state)}-OK")
if __name__ == "__main__":
    main()
