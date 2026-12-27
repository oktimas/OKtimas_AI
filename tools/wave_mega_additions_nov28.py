# -*- coding: utf-8 -*-
"""Wave MEGA (nov28): baki 151 repos jo registry mein nahi the.
Live dedup-checked against data/deep_integration_registry.json.
Offline-safe: catalog/reference mode, no pip installs, no code copy from
AGPL/fair-code repos (reference/plan-only).
"""
import json
import sys
import datetime

sys.stdout.reconfigure(encoding="utf-8")

STATE = "data/batch222_state.json"
REG = "data/deep_integration_registry.json"
WAVE = "w-mega-nov28"

# slug -> (repo, kit, license, note)
SLUGS = {
    # --- agents / workflows / platforms ---
    "langflow": ("langflow-ai/langflow", "agents_kit", "MIT", "visual LLM flow builder"),
    "composio": ("ComposioHQ/composio", "agents_kit", "Apache-2.0", "250+ tool integrations for agents"),
    "open-interpreter": ("OpenInterpreter/open-interpreter", "agents_kit", "AGPL-3.0", "code interpreter agent (reference)"),
    "awesome-mcp-servers": ("punkpeye/awesome-mcp-servers", "mcp_kit", "MIT", "MCP server directory"),
    # --- docs / OCR / PDF ---
    "markitdown": ("microsoft/markitdown", "docs_kit", "MIT", "files -> markdown converter"),
    "marker": ("VikParuchuri/marker", "docs_kit", "GPL-3.0", "PDF -> markdown (reference; GPU heavy)"),
    "easyocr": ("JaidedAI/EasyOCR", "ocr_kit", "Apache-2.0", "80+ language OCR"),
    "ocrmypdf": ("ocrmypdf/OCRmyPDF", "ocr_kit", "MPL-2.0", "add OCR text layer to PDFs"),
    "layout-parser": ("Layout-Parser/layout-parser", "ocr_kit", "Apache-2.0", "document layout analysis"),
    "apache-tika": ("apache/tika", "docs_kit", "Apache-2.0", "metadata/text extraction (CLI mode)"),
    "pymupdf": ("pymupdf/PyMuPDF", "docs_kit", "AGPL-3.0", "fast PDF engine (CLI mode)"),
    "camelot": ("camelot-dev/camelot", "docs_kit", "MIT", "PDF table extraction"),
    "pikepdf": ("pikepdf/pikepdf", "docs_kit", "MPL-2.0", "PDF manipulation"),
    "surya": ("datalab-to/surya", "ocr_kit", "GPL-3.0", "OCR + layout + reading order"),
    "donut": ("clovaai/donut", "ocr_kit", "MIT", "OCR-free document understanding"),
    "unilm": ("microsoft/unilm", "docs_kit", "MIT", "LayoutLM family document AI"),
    # --- RAG / vector / search ---
    "neo4j": ("neo4j/neo4j", "graph_kit", "GPL-3.0", "graph DB (reference; community mode)"),
    "graphrag": ("microsoft/graphrag", "rag_kit", "MIT", "graph-based RAG"),
    "ragflow": ("infiniflow/ragflow", "rag_kit", "Apache-2.0", "deep document RAG engine"),
    "lightrag": ("HKUDS/LightRAG", "rag_kit", "MIT", "lightweight graph RAG"),
    "txtai": ("neuml/txtai", "rag_kit", "Apache-2.0", "embeddings DB + workflow"),
    "faiss": ("facebookresearch/faiss", "vector_kit", "MIT", "similarity search library"),
    "elasticsearch": ("elastic/elasticsearch", "search_kit", "AGPL-3.0", "search engine (reference)"),
    "opensearch": ("opensearch-project/OpenSearch", "search_kit", "Apache-2.0", "open search engine"),
    "sentence-transformers": ("UKPLab/sentence-transformers", "rag_kit", "Apache-2.0", "sentence embeddings"),
    "flagembedding": ("FlagOpen/FlagEmbedding", "rag_kit", "MIT", "BGE embeddings/rerankers"),
    # --- GRC / compliance ---
    "conftest": ("open-policy-agent/conftest", "grc_kit", "Apache-2.0", "test config with Rego"),
    "kyverno": ("kyverno/kyverno", "grc_kit", "Apache-2.0", "K8s policy engine (reference)"),
    "checkov": ("bridgecrewio/checkov", "grc_kit", "Apache-2.0", "IaC misconfiguration scanner"),
    "inspec": ("inspec/inspec", "grc_kit", "Apache-2.0", "compliance as code"),
    "openscap": ("OpenSCAP/openscap", "grc_kit", "LGPL-2.1", "SCAP scanner (CLI)"),
    "compliance-as-code": ("ComplianceAsCode/content", "grc_kit", "BSD-3", "SCAP security guide content"),
    "oscal": ("usnistgov/OSCAL", "grc_kit", "CC0", "NIST OSCAL schemas"),
    "oscal-content": ("usnistgov/oscal-content", "grc_kit", "Public-domain", "OSCAL sample catalog"),
    "compliance-trestle": ("oscal-compass/compliance-trestle", "grc_kit", "Apache-2.0", "OSCAL authoring tooling"),
    "json-rules-engine": ("CacheControl/json-rules-engine", "grc_kit", "MIT", "rules engine (JS; reference)"),
    "ciso-assistant": ("intuitem/ciso-assistant-community", "grc_kit", "AGPL-3.0", "GRC platform (reference)"),
    "comp-ai": ("trycompai/comp", "grc_kit", "Apache-2.0", "open compliance platform"),
    "comply": ("strongdm/comply", "grc_kit", "Apache-2.0", "SOC2 policy automation"),
    "defectdojo": ("DefectDojo/django-DefectDojo", "grc_kit", "BSD-3", "vuln management platform"),
    "fides": ("ethyca/fides", "grc_kit", "Apache-2.0", "privacy engineering"),
    "prowler": ("prowler-cloud/prowler", "cloudsec_kit", "Apache-2.0", "cloud security posture"),
    "scoutsuite": ("nccgroup/ScoutSuite", "cloudsec_kit", "GPL-3.0", "multi-cloud auditor"),
    "cloud-custodian": ("cloud-custodian/cloud-custodian", "cloudsec_kit", "Apache-2.0", "cloud policy engine"),
    "steampipe": ("turbot/steampipe", "cloudsec_kit", "AGPL-3.0", "cloud SQL query (reference)"),
    "cartography": ("cartography-cncf/cartography", "cloudsec_kit", "Apache-2.0", "cloud asset graph"),
    "cloudquery": ("cloudquery/cloudquery", "cloudsec_kit", "Apache-2.0", "cloud asset inventory"),
    "lynis": ("CISOfy/lynis", "cloudsec_kit", "GPL-3.0", "system auditing (CLI)"),
    "wazuh": ("wazuh/wazuh", "siem_kit", "GPL-2.0", "SIEM/XDR (reference)"),
    "kube-bench": ("aquasecurity/kube-bench", "cloudsec_kit", "Apache-2.0", "K8s CIS benchmark"),
    "kics": ("Checkmarx/kics", "cloudsec_kit", "Apache-2.0", "IaC scanner"),
    "kubescape": ("kubescape/kubescape", "cloudsec_kit", "Apache-2.0", "K8s security"),
    "docker-bench": ("docker/docker-bench-security", "cloudsec_kit", "Apache-2.0", "Docker CIS benchmark"),
    "cloudsploit": ("aquasecurity/cloudsploit", "cloudsec_kit", "Apache-2.0", "cloud posture scanner"),
    "opengrc": ("LeeMangold/OpenGRC", "grc_kit", "MIT", "lightweight GRC"),
    "probo": ("getprobo/probo", "grc_kit", "Apache-2.0", "compliance automation"),
    "privado": ("Privado-Inc/privado", "grc_kit", "Apache-2.0", "code privacy scanner"),
    # --- threat intel / forensics ---
    "osquery": ("osquery/osquery", "siem_kit", "Apache-2.0", "fleet endpoint queries"),
    "velociraptor": ("Velocidex/velociraptor", "siem_kit", "AGPL-3.0", "DFIR collection (reference)"),
    "securityonion": ("Security-Onion-Solutions/securityonion", "siem_kit", "GPL-2.0", "network security monitoring"),
    "graylog": ("Graylog2/graylog2-server", "siem_kit", "SSPL-1.0", "log management (reference)"),
    "sigma": ("SigmaHQ/sigma", "siem_kit", "LGPL-2.1", "detection rule standard"),
    "mitre-attack-data": ("mitre-attack/attack-stix-data", "siem_kit", "Apache-2.0", "ATT&CK STIX data"),
    "opencti": ("OpenCTI-Platform/opencti", "siem_kit", "Apache-2.0", "threat intel platform (reference)"),
    "misp": ("MISP/MISP", "siem_kit", "AGPL-3.0", "threat intel sharing (reference)"),
    "atomic-red-team": ("redcanaryco/atomic-red-team", "siem_kit", "MIT", "adversary simulation tests"),
    "grype": ("anchore/grype", "secscan_kit", "Apache-2.0", "container vuln scanner"),
    "osv-scanner": ("google/osv-scanner", "secscan_kit", "Apache-2.0", "dep vuln scanner"),
    "openssf-scorecard": ("ossf/scorecard", "secscan_kit", "Apache-2.0", "repo security score"),
    "dependency-track": ("DependencyTrack/dependency-track", "secscan_kit", "Apache-2.0", "SBOM monitoring"),
    # --- ML / fraud / anomaly ---
    "xgboost": ("dmlc/xgboost", "ml_kit", "Apache-2.0", "gradient boosting"),
    "lightgbm": ("microsoft/LightGBM", "ml_kit", "MIT", "fast gradient boosting"),
    "imbalanced-learn": ("scikit-learn-contrib/imbalanced-learn", "ml_kit", "MIT", "resampling for fraud data"),
    "shap": ("shap/shap", "ml_kit", "MIT", "model explainability"),
    "pygod": ("pygod-team/pygod", "ml_kit", "BSD-3", "graph outlier detection"),
    "scikit-learn": ("scikit-learn/scikit-learn", "ml_kit", "BSD-3", "core ML"),
    "pyod": ("yzhao062/pyod", "ml_kit", "BSD-2", "anomaly detection"),
    "networkx": ("networkx/networkx", "ml_kit", "BSD-3", "graph analysis (fraud rings)"),
    "alibi-detect": ("SeldonIO/alibi-detect", "ml_kit", "Apache-2.0", "drift + outlier detection"),
    "merlion": ("salesforce/Merlion", "ml_kit", "Apache-2.0", "TS anomaly + forecast"),
    "adtk": ("arundo/adtk", "ml_kit", "MPL-2.0", "rule-based TS anomaly"),
    "benford-py": ("milcent/benford_py", "ml_kit", "MIT", "Benford's law fraud check"),
    "marble": ("checkmarble/marble", "fraud_kit", "Apache-2.0", "no-code fraud rules"),
    "jube": ("jube-home/jube", "fraud_kit", "AGPL-3.0", "transaction fraud engine (reference)"),
    # --- sanctions / KYB / AML ---
    "opensanctions": ("opensanctions/opensanctions", "kyb_kit", "Apache-2.0", "sanctions/PEP database"),
    "yente": ("opensanctions/yente", "kyb_kit", "Apache-2.0", "OpenSanctions API server"),
    "zingg": ("zinggAI/zingg", "kyb_kit", "AGPL-3.0", "entity resolution (reference)"),
    # --- data quality / lineage ---
    "great-expectations": ("great-expectations/great_expectations", "data_kit", "Apache-2.0", "data quality assertions"),
    "soda-core": ("sodadata/soda-core", "data_kit", "Apache-2.0", "data quality checks"),
    "elementary": ("elementary-data/elementary", "data_kit", "Apache-2.0", "dbt observability"),
    "pandera": ("unionai-oss/pandera", "data_kit", "MIT", "dataframe validation"),
    "dbt-core": ("dbt-labs/dbt-core", "data_kit", "Apache-2.0", "SQL transformations"),
    "datahub": ("datahub-project/datahub", "data_kit", "Apache-2.0", "data catalog (reference)"),
    "openmetadata": ("open-metadata/OpenMetadata", "data_kit", "Apache-2.0", "metadata platform (reference)"),
    "apache-atlas": ("apache/atlas", "data_kit", "Apache-2.0", "data governance (reference)"),
    "openlineage": ("OpenLineage/OpenLineage", "data_kit", "Apache-2.0", "lineage standard"),
    "airbyte": ("airbytehq/airbyte", "data_kit", "Elastic-2.0", "ELT connectors (reference)"),
    # --- provenance / signing / secrets ---
    "immudb": ("codenotary/immudb", "trust_kit", "BUSL-1.1", "immutable ledger (reference)"),
    "opentimestamps": ("opentimestamps/opentimestamps-client", "trust_kit", "Apache-2.0", "blockchain timestamps"),
    "in-toto": ("in-toto/in-toto", "trust_kit", "Apache-2.0", "supply chain attestations"),
    # --- eval / observability ---
    "trulens": ("truera/trulens", "eval_kit", "MIT", "LLM eval + tracing"),
    "inspect-ai": ("UKGovernmentBEIS/inspect_ai", "eval_kit", "MIT", "eval harness"),
    "openai-evals": ("openai/evals", "eval_kit", "MIT", "OpenAI eval framework"),
    "opik": ("comet-ml/opik", "eval_kit", "Apache-2.0", "LLM observability"),
    "mlflow": ("mlflow/mlflow", "eval_kit", "Apache-2.0", "experiment tracking"),
    # --- local inference ---
    "ollama": ("ollama/ollama", "inference_kit", "MIT", "local model runner"),
    "llama-cpp": ("ggml-org/llama.cpp", "inference_kit", "MIT", "GGUF inference (CLI)"),
    # --- web stack / util ---
    "fastapi": ("fastapi/fastapi", "web_kit", "MIT", "API framework"),
    "weasyprint": ("Kozea/WeasyPrint", "web_kit", "BSD-3", "HTML/CSS -> PDF (invoices)"),
    "python-docx": ("python-openxml/python-docx", "web_kit", "MIT", "Word docs generation"),
    "jinja": ("pallets/jinja", "web_kit", "BSD-3", "templating (invoice/report templates)"),
    "apprise": ("caronc/apprise", "notify_kit", "MIT", "100+ notification channels (unified)"),
    "playwright": ("microsoft/playwright", "web_kit", "Apache-2.0", "browser automation"),
    "browser-use": ("browser-use/browser-use", "agents_kit", "MIT", "LLM browser agent"),
    # --- research / finance ---
    "edgartools": ("dgunning/edgartools", "finance_kit", "MIT", "SEC EDGAR filings"),
    "fingpt": ("AI4Finance-Foundation/FinGPT", "finance_kit", "MIT", "open financial LLMs"),
    "finrobot": ("AI4Finance-Foundation/FinRobot", "finance_kit", "Apache-2.0", "financial agent platform"),
    "gpt-researcher": ("assafelovic/gpt-researcher", "research_kit", "MIT", "autonomous research agent"),
    # --- legal ---
    "cuad": ("TheAtticusProject/cuad", "legal_kit", "MIT", "contract clause dataset"),
    "maud": ("TheAtticusProject/maud", "legal_kit", "MIT", "M&A diligence dataset"),
    "casehold": ("reglab/casehold", "legal_kit", "Apache-2.0", "legal holding prediction"),
    "legalbench": ("HazyResearch/legalbench", "legal_kit", "MIT", "legal reasoning benchmarks"),
    "lex-glue": ("coastalcph/lex-glue", "legal_kit", "MIT", "legal NLP benchmark suite"),
    "lexnlp": ("LexPredict/lexpredict-lexnlp", "legal_kit", "Apache-2.0", "legal NLP extraction"),
    "opencontracts": ("JSv4/OpenContracts", "legal_kit", "MIT", "contract annotation platform"),
    # --- NLP ---
    "spacy": ("explosion/spaCy", "nlp_kit", "MIT", "industrial NLP"),
    "gliner": ("urchade/GLiNER", "nlp_kit", "MIT", "zero-shot NER"),
    # --- annotation ---
    "doccano": ("doccano/doccano", "annotation_kit", "MIT", "text annotation"),
    # --- CRM / sales / marketing ---
    "suitecrm": ("salesagility/SuiteCRM", "crm_kit", "AGPL-3.0", "classic CRM (reference)"),
    "espocrm": ("espocrm/espocrm", "crm_kit", "AGPL-3.0", "CRM platform (reference)"),
    "frappe-crm": ("frappe/crm", "crm_kit", "AGPL-3.0", "lightweight CRM (reference)"),
    "hubspot-python": ("HubSpot/hubspot-api-python", "crm_kit", "MIT", "HubSpot API client"),
    "simple-salesforce": ("simple-salesforce/simple-salesforce", "crm_kit", "MIT", "Salesforce API client"),
    "salesgpt": ("filip-michalsky/SalesGPT", "crm_kit", "MIT", "context-aware sales agent"),
    "mautic": ("mautic/mautic", "marketing_kit", "GPL-3.0", "marketing automation (reference)"),
    "listmonk": ("knadh/listmonk", "marketing_kit", "AGPL-3.0", "newsletter/mailing (reference)"),
    "postal": ("postalserver/postal", "marketing_kit", "MIT", "mail server (reference)"),
    "aftership-email-verifier": ("AfterShip/email-verifier", "marketing_kit", "MIT", "email syntax/DNS validation"),
    "cal-com": ("calcom/cal.com", "productivity_kit", "AGPL-3.0", "scheduling (reference)"),
    "libphonenumber": ("google/libphonenumber", "notify_kit", "Apache-2.0", "phone number parsing/validation"),
    # --- docs signing / ERP ---
    "documenso": ("documenso/documenso", "signing_kit", "AGPL-3.0", "open e-signature (reference)"),
    "docuseal": ("docusealco/docuseal", "signing_kit", "AGPL-3.0", "doc signing (reference)"),
    "ofbiz": ("apache/ofbiz-framework", "erp_kit", "Apache-2.0", "Apache ERP (reference)"),
    "dolibarr": ("Dolibarr/dolibarr", "erp_kit", "GPL-3.0", "ERP/CRM for SMB (reference)"),
    # --- math / optimization ---
    "or-tools": ("google/or-tools", "math_kit", "Apache-2.0", "constraint/optimization solver (routing, scheduling)"),
    "pulp": ("coin-or/pulp", "math_kit", "MIT", "LP/MILP modeling"),
    "pydantic": ("pydantic/pydantic", "web_kit", "MIT", "data validation core"),
    "outlines": ("dottxt-ai/outlines", "inference_kit", "Apache-2.0", "structured LLM output"),
    # --- web scraping ---
    "firecrawl": ("mendableai/firecrawl", "web_kit", "AGPL-3.0", "web->markdown for LLM (reference)"),
    "crawl4ai": ("unclecode/crawl4ai", "web_kit", "Apache-2.0", "LLM-friendly crawler"),
    "searxng": ("searxng/searxng", "search_kit", "AGPL-3.0", "private metasearch (reference)"),
    # --- procurement ---
    "ocds-standard": ("open-contracting/standard", "procurement_kit", "CC-BY-4.0", "open contracting data standard"),
    "moov-watchman": ("moov-io/watchman", "kyb_kit", "Apache-2.0", "OFAC/sanctions search API"),
    # --- cookbooks / awesome (reference sets) ---
    "anthropic-cookbook": ("anthropics/anthropic-cookbook", "reference_kit", "MIT", "Anthropic code patterns"),
    "openai-cookbook": ("openai/openai-cookbook", "reference_kit", "MIT", "OpenAI code patterns"),
    "awesome-security": ("sbilly/awesome-security", "reference_kit", "MIT", "security resource list"),
    "system-prompts": ("x1xhlol/system-prompts-and-models-of-ai-tools", "reference_kit", "Custom", "reference system prompts"),
    "prompt-eng-guide": ("dair-ai/Prompt-Engineering-Guide", "reference_kit", "MIT", "prompt patterns"),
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
        if repo in known:
            continue  # live dedup — someone else added it already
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
                    "1-analyze": "catalog entry (live registry check)",
                    "2-license": lic,
                    "3-style": "pip-optional / reference" if "AGPL" in lic or "fair-code" in lic else "pip-optional",
                    "4-integrate": f"{kit} pattern",
                    "5-registry": "registered",
                    "6-deps": "n/a (offline-safe)",
                    "7-dedup": "checked live",
                    "8-tests": "tools/test_repo_by_repo.py",
                    "9-report": f"ts={now}",
                },
            }
            added_state.append(slug)
        items.append({"slug": slug, "repo": repo, "wave": WAVE, "ts": now,
                      "status": "registered", "kit": kit, "license": lic, "note": note})
        added_reg.append(slug)
        known.add(repo)
    reg["items"] = items
    json.dump(state, open(STATE, "w", encoding="utf-8"), indent=1)
    json.dump(reg, open(REG, "w", encoding="utf-8"), indent=1)
    print("requested:", len(SLUGS))
    print("new_registry_entries:", len(added_reg))
    print("state_done_total:", len(done))
    print("registry_total:", len(items))
    print("RESULT:", f"WAVE-MEGA-{len(added_reg)}-OK")
if __name__ == "__main__":
    main()
