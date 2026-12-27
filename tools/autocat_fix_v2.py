# -*- coding: utf-8 -*-
"""Fix pass: re-categorize entries stuck in 'other'/'Wave-93' using repo path,
fill remaining modes (native for pip libs, plan-only for services)."""
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
REG = "data/deep_integration_registry.json"

KW = {
    "agents-framework": ["agent", "crewai", "autogen", "smolagent", "pydantic-ai", "agno", "openhands", "swe-agent", "aider", "cline", "browser-use", "skyvern", "rasa", "botpress", "typebot", "aihawk", "gpt-researcher", "storm", "open_deep_research", "claude-agent-sdk", "openai-agents"],
    "rag-search": ["langgraph", "langchain", "llama_index", "beir", "pyserini", "ir_datasets", "rag", "crawl4ai", "LibreChat", "cognee", "MinerU", "anything-llm"],
    "education-learning": ["khan", "anki", "fsrs", "freeCodeCamp", "exercism", "algorithms", "roadmap", "programming-books", "computer-science", "project-based", "edx", "moodle", "canvas-lms", "xapi", "adapt_", "h5p", "scorm", "scratch", "blockly", "code-dot-org", "quran", "camel_tools", "perseus", "katex", "mathjax", "manim", "sympy", "languagetool"],
    "mlops-data": ["mlflow", "feast", "kserve", "bentoml", "mlops", "data-engineering", "spark", "dbt", "kafka", "iceberg", "delta", "openlineage", "duckdb", "polars", "lancedb", "made-with-ml"],
    "sre-devops": ["sre", "litmus", "chaosmonkey", "terraform", "pulumi", "system-design", "devops", "windmill", "nocodb", "rustdesk", "sysadmin", "powershell", "activitywatch", "psutil", "pywinauto"],
    "docs-present": ["python-pptx", "python-docx", "marp", "slidev", "reveal.js", "quarto", "docusaurus", "typst", "awesome-cv", "jsonresume", "resume", "zotero"],
    "voice-audio": ["tts", "piper", "silero", "elevenlabs", "asterisk", "freeswitch", "fonoster", "common-voice", "kokoro", "demucs", "espeak", "whisper", "pipecat", "livekit", "coqui"],
    "ocr-docs": ["docling", "unstructured", "mineru", "ocr", "markitdown", "pdfplumber", "tika", "doctr", "marker", "label_studio", "cvat", "doccano", "penpot"],
    "ecommerce-jobs": ["remote_jobs", "remote-job", "jobspy", "free-for-dev", "postiz"],
    "helpdesk-crm": ["zammad", "osticket", "glpi", "helpdesk", "freescout", "chatwoot", "twenty", "espocrm", "suitecrm", "frappe", "odoo", "invoice_ninja", "beancount"],
    "nlp-sentiment": ["vader", "transformers", "lighthouse", "posthog", "monkeytype"],
    "serving": ["ollama", "vllm", "sglang", "tgi", "litellm", "comfyui"],
    "trading": ["nautilus_trader", "fingpt", "hedge-fund", "trading", "backtest", "paper"],
    "creative-media": ["musescore", "krita", "mealie", "recipe", "comfyui", "uhabits", "wger", "exercise-db", "openfoodfacts", "husbit"],
    "eval-benchmark": ["evals", "lm-evaluation", "hypothesis", "locust", "bandit", "interpreter"],
    "compliance-policy": ["opa", "oscal", "kyverno", "checkov", "inspec", "openscap", "ciso", "trestle", "openfga", "spicedb", "cerbos", "casbin", "vault", "sops", "zitadel", "keycloak"],
    "observability": ["langfuse", "phoenix", "langsmith", "opentelemetry", "helicone", "opik"],
}

MODE_NATIVE_KW = ["python", "pdfplumber", "fpdf", "beancount", "rapidfuzz", "pandas", "scikit", "pyod", "statsmodel", "mt940", "ofxtools", "quickbooks", "xero", "plaid", "twilio", "stripe", "razorpay", "easypost", "soda", "evidently", "presidio", "llm-guard", "guardrails", "langfuse", "deepeval", "ragas", "promptfoo", "garak", "opentelemetry", "splink", "dedupe", "recordlinkage", "prophet", "darts", "sktime", "markitdown", "docling", "easyocr", "paddleocr", "ocrmypdf", "invoice2data", "pydantic-ai", "smolagents", "langgraph", "langchain", "haystack", "litellm", "instructor", "mem0", "graphiti", "letta", "zep", "crewai", "autogen", "semantic-kernel", "pyrit", "sympy", "whisper", "transformers", "mlflow", "duckdb", "polars", "psutil", "pywinauto", "crawl4ai", "vader", "kokoro", "demucs", "espeak", "python-pptx", "python-docx", "piper", "silero", "unstructured", "e2b", "browser-use", "typing", "bandit", "locust", "hypothesis", "fsrs", "camel_tools", "quran-json", "languagetool", "libretranslate", "py-fsrs"]
MODE_PLAN_KW = ["neo4j", "weaviate", "milvus", "qdrant", "pgvector", "chroma", "minio", "kafka", "rabbitmq", "vault", "keycloak", "grafana", "prometheus", "metabase", "superset", "odoo", "erpnext", "airflow", "temporal", "n8n", "dify", "flowise", "langflow", "argo", "kubernetes", "cilium", "wazuh", "falco", "openscap", "kyverno", "spicedb", "openfga", "cerbos", "zitadel", "spire", "spiffe", "firecracker", "gvisor", "kata", "moby", "ollama", "vllm", "sglang", "llama.cpp", "open-webui", "next.js", "react", "woocommerce", "ghost", "akaunting", "lago", "killbill", "docuseal", "novu", "kong", "envoy", "camunda", "dagster", "kubeflow", "jube", "comply", "ciso", "hydra", "kratos", "keto", "authelia", "trillian", "rekor", "cosign", "cuda", "spark", "kserve", "dbt", "iceberg", "delta", "openlineage", "postgres", "redis", "minio", "kafka", "asterisk", "freeswitch", "fonoster", "openfoodfacts", "edx", "moodle", "canvas-lms", "zammad", "osticket", "glpi", "freescout", "chatwoot", "twenty", "espocrm", "suitecrm", "nocodb", "rustdesk", "penpot", "typst", "marp", "slidev", "reveal", "docusaurus", "quarto", "postiz", "windmill", "posthog", "anything-llm", "librechat", "comfyui", "kaTeX", "mathjax", "manim", "3b1b", "perseus", "freecodecamp", "exercism", "developer-roadmap", "free-programming-books", "ossu", "project-based", "system-design-primer", "tech-interview", "lighthouse", "monkeytype", "label-studio", "cvat", "doccano", "activitywatch", "made-with-ml", "mlops-zoomcamp", "awesome", "machine-learning-systems", "data-engineering", "sre", "howtheysre", "chaosmonkey", "litmus", "pulumi", "terraform", "system-design-101", "sre-interview", "the-art-of-command-line", "devops-exercises", "powershell", "openai-cookbook", "anthropic", "awesome-chatgpt", "prompt-engineering", "ai-agents-for-beginners", "generative-ai", "GenAI_Agents", "awesome-llm-apps", "awesome-ai-agents", "system-prompts", "free-for-dev", "resume-matcher", "resume-schema", "jobspy", "remote-jobs", "remote-job", "awesome-cv", "jsonresume", "uhabits", "wger", "exercise-db", "mealie", "recipe", "zotero", "quran", "scratch", "blockly", "code-dot-org", "musescore", "krita", "adapt", "h5p", "scorm", "khan", "elevenlabs", "common-voice", "TTS", "asterisk", "espeak", "openinterpreter", "openhands", "swe-agent", "aider", "cline", "gpt-researcher", "storm", "open_deep_research", "fingpt", "hedge-fund", "nautilus", "comfyui", "jube", "marble", "xapi", "beir", "pyserini", "ir_datasets", "MinerU", "cognee", "lancedb", "LibreChat", "bandit", "lm-evaluation", "docs"]

def cat_of(slug, path):
    t = (path + " " + slug).lower()
    for cat, kws in KW.items():
        for kw in kws:
            if kw.lower() in t:
                return cat
    return None

def mode_of(path):
    p = path.lower()
    for kw in MODE_PLAN_KW:
        if kw in p:
            return "plan-only"
    for kw in MODE_NATIVE_KW:
        if kw in p:
            return "native"
    return None

r = json.load(open(REG, encoding="utf-8"))
repos = r["repos"]
fixed_cat = fixed_mode = 0
for slug, v in repos.items():
    path = v.get("repo") or ""
    if v.get("category") in ("other", "Wave-93", None, ""):
        c = cat_of(slug, path)
        if c:
            v["category"] = c
            fixed_cat += 1
    if not v.get("mode"):
        m = mode_of(path)
        if m:
            v["mode"] = m
            fixed_mode += 1
# default remaining modes: plan-only (safe = no code copy)
for slug, v in repos.items():
    if not v.get("mode"):
        v["mode"] = "plan-only"
        fixed_mode += 1
json.dump(r, open(REG, "w", encoding="utf-8"), indent=1)

from collections import Counter
print("cats fixed:", fixed_cat, "| modes fixed:", fixed_mode)
print("uncategorized:", sum(1 for v in repos.values() if not v.get("category")))
print("mode-unknown:", sum(1 for v in repos.values() if not v.get("mode")))
print("cats:", Counter(v.get('category') for v in repos.values()).most_common(30))
print("modes:", Counter(v.get('mode') for v in repos.values()).most_common(5))
print("RESULT: AUTOCAT-V2-DONE")
