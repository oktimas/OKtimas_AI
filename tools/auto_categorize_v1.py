# -*- coding: utf-8 -*-
"""Auto-categorize + mode-fill for 288 repos (Phase 1 gaps cleanup).
Deterministic keyword rules per pillar/topic; no LLM calls.
"""
import json, sys
sys.stdout.reconfigure(encoding="utf-8")

REG = "data/deep_integration_registry.json"

CAT_RULES = [
    # (category, keywords in repo path or slug)
    ("agents-framework", ["agent", "crewai", "autogen", "smolagent", "dspy", "pydantic-ai", "swarm", "agno", "mastra", "metagpt", "autogpt", "openhands", "aider", "cline"]),
    ("rag-vector", ["rag", "graphrag", "vector", "qdrant", "milvus", "weaviate", "pgvector", "chroma", "pinecone", "embed", "retriev"]),
    ("memory", ["mem0", "letta", "zep", "graphiti", "memory", "memg"]),
    ("orchestration-workflow", ["n8n", "temporal", "airflow", "prefect", "dagster", "trigger", "inngest", "restate", "dbos", "kubeflow", "flowise", "langflow", "dify", "activepieces"]),
    ("observability", ["langfuse", "phoenix", "langsmith", "opentelemetry", "openllmetry", "openlit", "helicone", "opik", "prometheus", "grafana", "evidently"]),
    ("guardrails-safety", ["guardrail", "presidio", "llm-guard", "rebuff", "vigil", "garak", "pyrit", "invariant", "camel", "nemo"]),
    ("eval-benchmark", ["promptfoo", "deepeval", "ragas", "evals", "autoevals", "tau-bench", "swe-bench", "agentbench", "inspect", "deepteam", "giskard", "harmbench", "jailbreak"]),
    ("compliance-policy", ["opa", "oscal", "compliance", "kyverno", "checkov", "inspec", "openscap", "ciso", "defectdojo", "fides", "trestle", "cedar", "openfga", "spicedb", "cerbos", "casbin", "oso", "topaz", "opal", "keycloak", "authentik", "kratos", "hydra", "keto", "zitadel", "authelia", "spiffe", "spire", "vault", "openbao", "sops", "external-secrets", "trillian", "rekor", "cosign", "sigstore"]),
    ("security-scan", ["trivy", "syft", "gitleaks", "trufflehog", "detect-secrets", "semgrep", "falco", "lynis", "wazuh", "kube-bench", "scoutsuite", "prowler", "custodian", "steampipe", "cloudquery", "cartography", "grype"]),
    ("data-quality", ["great-expectations", "soda", "datahub", "amundsen", "dagster", "marble", "anomaly", "outlier", "benford", "pyod", "adtk", "fraud"]),
    ("ecommerce", ["shopify", "amazon", "woocommerce", "gumroad", "lemonsqueezy", "keepa", "sp-api", "selling-partner", "inventree", "tiktok"]),
    ("finance-accounting", ["invoice", "beancount", "firefly", "actual", "akaunting", "erpnext", "odoo", "lago", "killbill", "stripe", "razorpay", "plaid", "quickbooks", "xero", "ledger", "tax", "pnl", "accounting"]),
    ("ocr-docs", ["tesseract", "paddleocr", "easyocr", "ocr", "docling", "unstructured", "marker", "markitdown", "pdfplumber", "tika", "doctr", "invoice2data", "docuseal"]),
    ("voice-audio", ["whisper", "tts", "coqui", "pipecat", "livekit", "silero", "voice", "stt", "speech", "realtime"]),
    ("vision-screen", ["ocrmy", "yolo", "vision", "screen", "screenshot", "playwright", "browser", "computer-use", "omnipc"]),
    ("mcp-protocol", ["mcp", "modelcontextprotocol", "a2a", "gateway"]),
    ("llm-serving", ["ollama", "vllm", "sglang", "tgi", "llama.cpp", "gguf", "litellm", "portkey", "kong", "envoy"]),
    ("devops-k8s", ["argo", "kubernetes", "k8s", "helm", "istio", "cilium", "docker", "firecracker", "gvisor", "kata", "nsjail", "bubblewrap", "moby"]),
    ("research-learning", ["awesome", "cookbook", "guide", "beginners", "prompt-engineering", "tutorial", "skills", "agents-towards"]),
    ("geospatial", ["geosp", "map", "gdal", "osm", "fiona", "shapely", "folium"]),
    ("energy-sim", ["energy", "solar", "pv", "battery", "emhass", "pyfmi", "calliope", "oemof"]),
    ("eda-electrical", ["spice", "kicad", "ngspice", "fritzing", "eda", "schem"]),
    ("drone-photogrammetry", ["drone", "open DroneMap".lower(), "odm", "webodm", "photogrammetry", "pix4d", "opendronemap", "ardupilot", "px4"]),
    ("forecast-stats", ["prophet", "statsmodel", "darts", "statsforecast", "sktime", "neuralprophet", "scikit", "pandas", "splink", "dedupe", "recordlinkage", "rapidfuzz"]),
    ("dedup-matching", ["splink", "dedupe", "recordlinkage", "rapidfuzz", "entity"]),
    ("payments", ["stripe", "paypal", "razorpay", "plaid", "payment"]),
    ("cms-web", ["wordpress", "ghost", "next.js", "react", "streamlit", "gradio", "chainlit", "open-webui", "assistant-ui", "copilotkit", "novu", "knock", "chatwoot", "metabase", "superset"]),
    ("crm-support", ["crm", "twenty", "chatwoot", "salesgpt", "helpdesk"]),
    ("kyc-sanctions", ["opensanctions", "yente", "kyc", "sanction", "aml"]),
]

MODE_RULES = [
    ("native", ["tesseract-ocr/tesseract", "openai/whisper", "jsvine/pdfplumber", "py-pdf/fpdf2", "invoiceninja", "beancount", "rapidfuzz", "RapidFuzz", "pandas", "scikit", "pyod", "adtk", "statsmodel", "mt940", "ofxtools", "python-quickbooks", "xero-python", "plaid-python", "twilio-python", "stripe-python", "razorpay", "easypost", "soda-core", "great-expectations", "evidently", "presidio", "llm-guard", "guardrails", "NeMo-Guardrails", "langfuse", "deepeval", "ragas", "promptfoo", "garak", "opentelemetry", "splink", "dedupe", "recordlinkage", "prophet", "darts", "statsforecast", "sktime", "neural_prophet", "markitdown", "docling", "marker", "EasyOCR", "PaddleOCR", "OCRmyPDF", "invoice2data", "pydantic-ai", "smolagents", "langgraph", "langchain", "haystack", "litellm", "instructor", "mem0", "graphiti", "letta", "zep", "crewAI", "autogen", "semantic-kernel", "pyRIT", "PyRIT", "benford", "marble"]),
    ("plan-only", ["neo4j", "weaviate", "milvus", "qdrant", "pgvector", "minio", "kafka", "rabbitmq", "vault", "keycloak", "authentik", "grafana", "prometheus", "metabase", "superset", "odoo", "erpnext", "airflow", "temporal", "n8n", "dify", "flowise", "langflow", "argo", "kubernetes", "istio", "cilium", "wazuh", "falco", "openscap", "kyverno", "opa", "gatekeeper", "spicedb", "openfga", "cerbos", "zitadel", "spire", "spiffe", "firecracker", "gvisor", "kata", "moby", "ollama", "vllm", "sglang", "tgi", "llama.cpp", "open-webui", "next.js", "react", "woocommerce", "ghost", "akaunting", "lago", "killbill", "docuseal", "novu", "kong", "envoy", "camunda", "dagster", "kubeflow", "jube", "comply", "ciso-assistant", "hydra", "kratos", "keto", "authelia", "trillian", "rekor", "cosign", "sys", "cuda"]),
]

def cat_of(path, slug):
    text = (path + " " + slug).lower()
    for cat, kws in CAT_RULES:
        for kw in kws:
            if kw.lower() in text:
                return cat
    return "other"

def mode_of(path, slug):
    text = path + " " + slug
    for m, kws in MODE_RULES:
        for kw in kws:
            if kw.lower() in text.lower():
                return m
    return None

r = json.load(open(REG, encoding="utf-8"))
repos = r["repos"]
catted, moded = 0, 0
for slug, v in repos.items():
    path = v.get("repo") or v.get("path") or ""
    if not v.get("category"):
        c = cat_of(path, slug)
        v["category"] = c
        catted += 1
    if not v.get("mode"):
        m = mode_of(path, slug)
        if m:
            v["mode"] = m
            moded += 1
json.dump(r, open(REG, "w", encoding="utf-8"), indent=1)

from collections import Counter
cats = Counter(v.get("category") for v in repos.values())
modes = Counter(v.get("mode") for v in repos.values())
print("categories set:", catted, "| modes set:", moded, "| total:", len(repos))
print("uncategorized now:", sum(1 for v in repos.values() if not v.get("category")))
print("mode-unknown now:", sum(1 for v in repos.values() if not v.get("mode")))
print("top cats:", cats.most_common(12))
print("modes:", modes.most_common(6))
print("RESULT: AUTOCAT-V1-DONE")
