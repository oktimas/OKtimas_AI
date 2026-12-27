"""Extra Beneficial Repos engine (2026-11-22 recommendation list) — OKTIMAS.

61 repos across 7 categories (A-G). Dedupe-aware: repos already in
data/deep_integration_registry.json are skipped automatically.
AGPL/GPL/source-available repos registered as plan-only/reference-only
(no code copy). No network, no install, no execute — registry + memory only.

Usage:
  python tools/extra_beneficial_engine.py --plan
  python tools/extra_beneficial_engine.py --run
"""
from __future__ import annotations
import json, os, sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import memory_layer as ml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = os.path.join(ROOT, "data", "deep_integration_registry.json")

# (name, github, license, mode, kit)
# mode: native = MIT/Apache/BSD/MPL/LGPL ok | plan-only = AGPL/GPL/fair-code
REPOS = [
    # A. Brain / agents / LLM gateway
    ("litellm", "BerriAI/litellm", "MIT", "native", "ai_builder_kit"),
    ("dspy", "stanfordnlp/dspy", "MIT", "native", "ai_builder_kit"),
    ("pydantic-ai", "pydantic/pydantic-ai", "MIT", "native", "ai_builder_kit"),
    ("agno", "agno-agi/agno", "MPL-2.0", "native", "ai_builder_kit"),
    ("semantic-kernel", "microsoft/semantic-kernel", "MIT", "native", "ai_builder_kit"),
    ("instructor", "567-labs/instructor", "MIT", "native", "ai_builder_kit"),
    ("haystack", "deepset-ai/haystack", "Apache-2.0", "native", "ai_builder_kit"),
    ("mcp-python-sdk", "modelcontextprotocol/python-sdk", "MIT", "native", "ai_builder_kit"),
    ("fastmcp", "jlowin/fastmcp", "Apache-2.0", "native", "ai_builder_kit"),
    ("vllm", "vllm-project/vllm", "Apache-2.0", "native", "ai_builder_kit"),
    ("ollama", "ollama/ollama", "MIT", "native", "ai_builder_kit"),
    ("aider", "Aider-AI/aider", "Apache-2.0", "native", "agents_kit"),
    ("swe-agent", "SWE-agent/SWE-agent", "MIT", "native", "agents_kit"),
    ("open-interpreter", "OpenInterpreter/open-interpreter", "AGPL-3.0", "plan-only", "agents_kit"),
    ("open-webui", "open-webui/open-webui", "BSD-3+branding", "plan-only", "ai_builder_kit"),
    ("librechat", "danny-avila/LibreChat", "MIT", "plan-only", "ai_builder_kit"),
    # B. Memory / RAG / documents
    ("letta", "letta-ai/letta", "Apache-2.0", "native", "ai_builder_kit"),
    ("graphiti", "getzep/graphiti", "Apache-2.0", "native", "ai_builder_kit"),
    ("cognee", "topoteretes/cognee", "Apache-2.0", "native", "ai_builder_kit"),
    ("lightrag", "HKUDS/LightRAG", "MIT", "native", "ai_builder_kit"),
    ("ragflow", "infiniflow/ragflow", "Apache-2.0", "plan-only", "ai_builder_kit"),
    ("markitdown", "microsoft/markitdown", "MIT", "native", "doc_intel_kit"),
    ("mineru", "opendatalab/MinerU", "AGPL-3.0", "plan-only", "doc_intel_kit"),
    ("marker", "datalab-to/marker", "GPL-3.0+commercial", "plan-only", "doc_intel_kit"),
    # C. Data / infra / workflows
    ("duckdb", "duckdb/duckdb", "MIT", "native", "data_kit"),
    ("polars", "pola-rs/polars", "MIT", "native", "data_kit"),
    ("lancedb", "lancedb/lancedb", "Apache-2.0", "native", "ai_builder_kit"),
    ("weaviate", "weaviate/weaviate", "BSD-3", "plan-only", "ai_builder_kit"),
    ("milvus", "milvus-io/milvus", "Apache-2.0", "plan-only", "ai_builder_kit"),
    ("minio", "minio/minio", "AGPL-3.0", "plan-only", "data_kit"),
    ("temporal", "temporalio/temporal", "MIT", "plan-only", "workflow_kit"),
    ("prefect", "PrefectHQ/prefect", "Apache-2.0", "native", "workflow_kit"),
    ("dagster", "dagster-io/dagster", "Apache-2.0", "native", "workflow_kit"),
    ("activepieces", "activepieces/activepieces", "MIT", "plan-only", "api_kit"),
    ("windmill", "windmill-labs/windmill", "AGPL-3.0", "plan-only", "api_kit"),
    ("dbt-core", "dbt-labs/dbt-core", "Apache-2.0", "native", "data_kit"),
    ("airflow", "apache/airflow", "Apache-2.0", "native", "workflow_kit"),
    # D. Observability / eval / security
    ("opentelemetry-python", "open-telemetry/opentelemetry-python", "Apache-2.0", "native", "observability_kit"),
    ("phoenix", "Arize-ai/phoenix", "Elastic-2.0", "plan-only", "observability_kit"),
    ("prometheus-client", "prometheus/client_python", "Apache-2.0", "native", "observability_kit"),
    ("inspect-ai", "UKGovernmentBEIS/inspect_ai", "MIT", "native", "eval_kit"),
    ("lm-evaluation-harness", "EleutherAI/lm-evaluation-harness", "MIT", "native", "eval_kit"),
    ("hypothesis", "HypothesisWorks/hypothesis", "MPL-2.0", "native", "eval_kit"),
    ("locust", "locustio/locust", "MIT", "native", "testing_kit"),
    ("semgrep", "semgrep/semgrep", "LGPL-2.1", "native", "security_kit"),
    ("trivy", "aquasecurity/trivy", "Apache-2.0", "native", "security_kit"),
    ("gitleaks", "gitleaks/gitleaks", "MIT", "native", "security_kit"),
    ("bandit", "PyCQA/bandit", "Apache-2.0", "native", "security_kit"),
    ("syft", "anchore/syft", "Apache-2.0", "native", "security_kit"),
    # E. Browser / desktop control
    ("crawl4ai", "unclecode/crawl4ai", "Apache-2.0", "native", "research_kit"),
    ("stagehand", "browserbase/stagehand", "MIT", "plan-only", "browser_kit"),
    ("skyvern", "Skyvern-AI/skyvern", "AGPL-3.0", "plan-only", "browser_kit"),
    ("pywinauto", "pywinauto/pywinauto", "BSD-3", "native", "desktop_kit"),
    ("psutil", "giampaolo/psutil", "BSD-3", "native", "desktop_kit"),
    ("watchdog", "gorakhargosh/watchdog", "Apache-2.0", "native", "desktop_kit"),
    # F. Content / media / publishing
    ("kokoro", "hexgrad/kokoro", "Apache-2.0", "native", "media_tts_kit"),
    ("demucs", "adefossez/demucs", "MIT", "native", "media_tts_kit"),
    ("typst", "typst/typst", "Apache-2.0", "native", "report_kit"),
    ("postiz", "gitroomhq/postiz-app", "AGPL-3.0", "plan-only", "social_kit"),
    ("mixpost", "inovector/mixpost", "MIT", "plan-only", "social_kit"),
    # G. Finance (paper-only)
    ("nautilus_trader", "nautechsystems/nautilus_trader", "LGPL-3.0", "native-paper-only", "finance_kit"),
]


def load_registry() -> dict:
    with open(REG, encoding="utf-8") as f:
        return json.load(f)


def save_registry(reg: dict) -> None:
    with open(REG, "w", encoding="utf-8") as f:
        json.dump(reg, f, indent=1, ensure_ascii=False)


def existing_names() -> set:
    reg = load_registry()
    return {k.split("/")[-1].lower() for k in reg["repos"]}


def run() -> dict:
    reg = load_registry()
    have = existing_names()
    added, skipped = [], []
    for name, gh, lic, mode, kit in REPOS:
        if name.lower() in have or gh.split("/")[-1].lower() in have:
            skipped.append(name)
            continue
        reg["repos"][gh] = {
            "repo": gh, "style": "pip-optional" if mode.startswith("native") else "plan-only",
            "kit": kit, "license": lic, "mode": mode, "deep": True,
            "ts": datetime.now().isoformat(),
        }
        ml.mem_add(f"registered {name} :: https://github.com/{gh} ({lic}, {mode})",
                   ns=f"wextra_{name}")
        added.append(name)
    if added:
        save_registry(reg)
    return {"total": len(REPOS), "added": added, "skipped_dedupe": skipped,
            "registry_size": len(reg["repos"])}


if __name__ == "__main__":
    if "--run" in sys.argv:
        r = run()
        print(f"ADDED {len(r['added'])}/{r['total']} (dedupe-skipped {len(r['skipped_dedupe'])})")
        for n in r["added"]:
            print("  +", n)
        if r["skipped_dedupe"]:
            print("already native:", ", ".join(r["skipped_dedupe"]))
        print("registry size:", r["registry_size"])
    else:
        have = existing_names()
        missing = [n for n, *_ in REPOS if n.lower() not in have]
        print(f"PLAN: {len(REPOS)} total, {len(missing)} to add:")
        for n in missing:
            print("  -", n)
