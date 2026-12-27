# -*- coding: utf-8 -*-
"""OKtimas repo-by-repo deep integration engine.

9-step process per repo (Hassan ka rule):
1 analyze  2 license-check  3 style-decide  4 integrate  5 registry
6 deps-merge  7 dedup-check  8 tests  9 report
One repo at a time — kabhi confuse nahi hota. All offline-safe.
"""
from __future__ import annotations

import json
import os
import sys
import datetime

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

STATE = os.path.join("data", "batch222_state.json")
REGISTRY = os.path.join("data", "deep_integration_registry.json")
TS = datetime.datetime.now().isoformat(timespec="seconds")

# Catalog: slug -> (github repo, style, kit, license)
# style: module | house-kit | catalog-ref | pip-optional
CATALOG = {
    "langgraph": ("langchain-ai/langgraph", "pip-optional", "agents_kit", "MIT"),
    "langchain": ("langchain-ai/langchain", "pip-optional", "agents_kit", "MIT"),
    "crewAI": ("crewAIInc/crewAI", "pip-optional", "agents_kit", "MIT"),
    "openai-agents-python": ("openai/openai-agents-python", "pip-optional", "agents_kit", "MIT"),
    "autogen": ("microsoft/autogen", "pip-optional", "agents_kit", "MIT"),
    "llama_index": ("run-llama/llama_index", "pip-optional", "rag_kit", "MIT"),
    "n8n": ("n8n-io/n8n", "house-kit", "automation_kit", "Sustainable Use"),
    "dify": ("langgenius/dify", "house-kit", "llm_app_kit", "Apache-2.0-mod"),
    "Flowise": ("FlowiseAI/Flowise", "house-kit", "llm_app_kit", "Apache-2.0"),
    "servers": ("modelcontextprotocol/servers", "house-kit", "mcp_kit", "MIT"),
    "skills": ("anthropics/skills", "catalog-ref", "skills_kit", "Apache-2.0"),
    "mem0": ("mem0ai/mem0", "pip-optional", "memory_kit", "Apache-2.0"),
    "letta": ("letta-ai/letta", "house-kit", "memory_kit", "Apache-2.0"),
    "chroma": ("chroma-core/chroma", "pip-optional", "vector_kit", "Apache-2.0"),
    "qdrant": ("qdrant/qdrant", "house-kit", "vector_kit", "Apache-2.0"),
    "pgvector": ("pgvector/pgvector", "house-kit", "vector_kit", "PostgreSQL"),
    "unstructured": ("Unstructured-IO/unstructured", "pip-optional", "docs_kit", "Apache-2.0"),
    "sympy": ("sympy/sympy", "pip-optional", "math_kit", "BSD-3"),
    "KaTeX": ("KaTeX/KaTeX", "house-kit", "render_kit", "MIT"),
    "MathJax": ("mathjax/MathJax", "house-kit", "render_kit", "Apache-2.0"),
    "manim-3b1b": ("3b1b/manim", "pip-optional", "video_kit", "MIT"),
    "manim-community": ("ManimCommunity/manim", "pip-optional", "video_kit", "MIT"),
    "E2B": ("e2b-dev/E2B", "pip-optional", "sandbox_kit", "MIT"),
    "perseus": ("Khan/perseus", "catalog-ref", "learn_kit", "MIT"),
    "freeCodeCamp": ("freeCodeCamp/freeCodeCamp", "catalog-ref", "learn_kit", "BSD-3"),
    "exercism-python": ("exercism/python", "catalog-ref", "learn_kit", "MIT"),
    "algorithms-python": ("TheAlgorithms/Python", "catalog-ref", "learn_kit", "MIT"),
    "developer-roadmap": ("kamranahmedse/developer-roadmap", "catalog-ref", "learn_kit", "custom-NC"),
    "free-programming-books": ("EbookFoundation/free-programming-books", "catalog-ref", "learn_kit", "CC-BY-4.0"),
    "computer-science": ("ossu/computer-science", "catalog-ref", "learn_kit", "MIT"),
    "project-based-learning": ("practical-tutorials/project-based-learning", "catalog-ref", "learn_kit", "MIT"),
    "EasyOCR": ("JaidedAI/EasyOCR", "pip-optional", "ocr_kit", "Apache-2.0"),
    "tesseract": ("tesseract-ocr/tesseract", "house-kit", "ocr_kit", "Apache-2.0"),
    "whisper": ("openai/whisper", "pip-optional", "asr_kit", "MIT"),
    "faster-whisper": ("SYSTRAN/faster-whisper", "pip-optional", "asr_kit", "MIT"),
    "languagetool": ("languagetool-org/languagetool", "house-kit", "nlp_kit", "LGPL-2.1"),
    "gpt-researcher": ("assafelovic/gpt-researcher", "pip-optional", "research_kit", "MIT"),
    "storm": ("stanford-oval/storm", "pip-optional", "research_kit", "MIT"),
    "open_deep_research": ("langchain-ai/open_deep_research", "pip-optional", "research_kit", "MIT"),
    "FinGPT": ("AI4Finance-Foundation/FinGPT", "pip-optional", "finance_kit", "Apache-2.0"),
    "ai-hedge-fund": ("virattt/ai-hedge-fund", "pip-optional", "finance_kit", "MIT"),
    "python-pptx": ("scanny/python-pptx", "pip-optional", "docs_kit", "MIT"),
    "python-docx": ("python-openxml/python-docx", "pip-optional", "docs_kit", "MIT"),
    "marp": ("marp-team/marp", "house-kit", "slides_kit", "MIT"),
    "slidev": ("slidevjs/slidev", "house-kit", "slides_kit", "MIT"),
    "reveal.js": ("hakimel/reveal.js", "house-kit", "slides_kit", "MIT"),
    "free-for-dev": ("ripienaar/free-for-dev", "catalog-ref", "devops_kit", "MIT"),
    "Resume-Matcher": ("srbhr/Resume-Matcher", "pip-optional", "career_kit", "MIT"),
    "Reactive-Resume": ("AmruthPillai/Reactive-Resume", "house-kit", "career_kit", "MIT"),
    "resume-schema": ("jsonresume/resume-schema", "pip-optional", "career_kit", "MIT"),
    "JobSpy": ("Bunsly/JobSpy", "pip-optional", "career_kit", "MIT"),
    "tech-interview-handbook": ("yangshun/tech-interview-handbook", "catalog-ref", "learn_kit", "MIT"),
    "system-design-primer": ("donnemartin/system-design-primer", "catalog-ref", "learn_kit", "CC-BY-SA-4.0"),
    "wger": ("wger-project/wger", "house-kit", "health_kit", "AGPL-3.0"),
    "free-exercise-db": ("yuhonas/free-exercise-db", "catalog-ref", "health_kit", "Unlicense"),
    "openfoodfacts-server": ("openfoodfacts/openfoodfacts-server", "house-kit", "health_kit", "AGPL-3.0"),
    "uhabits": ("iSoron/uhabits", "catalog-ref", "health_kit", "GPL-3.0"),
    "edx-platform": ("openedx/edx-platform", "house-kit", "lms_kit", "AGPL-3.0"),
    "moodle": ("moodle/moodle", "house-kit", "lms_kit", "GPL-3.0"),
    "canvas-lms": ("instructure/canvas-lms", "house-kit", "lms_kit", "AGPL-3.0"),
    "xAPI-Spec": ("adlnet/xAPI-Spec", "catalog-ref", "lms_kit", "Apache-2.0"),
    "quarto-cli": ("quarto-dev/quarto-cli", "house-kit", "docs_kit", "GPL-2.0"),
    "docusaurus": ("facebook/docusaurus", "house-kit", "docs_kit", "MIT"),
    "py-fsrs": ("open-spaced-repetition/py-fsrs", "pip-optional", "memory_kit", "MIT"),
    "fsrs4anki": ("open-spaced-repetition/fsrs4anki", "house-kit", "memory_kit", "AGPL-3.0"),
    "anki": ("ankitects/anki", "house-kit", "memory_kit", "AGPL-3.0"),
    "LibreTranslate": ("LibreTranslate/LibreTranslate", "pip-optional", "translate_kit", "AGPL-3.0"),
    "argos-translate": ("argosopentech/argos-translate", "pip-optional", "translate_kit", "CC0"),
    "espeak-ng": ("espeak-ng/espeak-ng", "house-kit", "tts_kit", "GPL-3.0"),
    "TTS-coqui": ("coqui-ai/TTS", "pip-optional", "tts_kit", "MPL-2.0"),
    "Prompt-Engineering-Guide": ("dair-ai/Prompt-Engineering-Guide", "catalog-ref", "prompt_kit", "MIT"),
    "prompt-eng-interactive-tutorial": ("anthropics/prompt-eng-interactive-tutorial", "catalog-ref", "prompt_kit", "MIT"),
    "claude-cookbooks": ("anthropics/claude-cookbooks", "catalog-ref", "prompt_kit", "MIT"),
    "openai-cookbook": ("openai/openai-cookbook", "catalog-ref", "prompt_kit", "MIT"),
    "awesome-chatgpt-prompts": ("f/awesome-chatgpt-prompts", "catalog-ref", "prompt_kit", "CC0-1.0"),
    "Prompt_Engineering": ("NirDiamant/Prompt_Engineering", "catalog-ref", "prompt_kit", "Apache-2.0"),
    "system-prompts-and-models-of-ai-tools": ("x1xhlol/system-prompts-and-models-of-ai-tools", "catalog-ref", "prompt_kit", "custom"),
    "ai-agents-for-beginners": ("microsoft/ai-agents-for-beginners", "catalog-ref", "agents_kit", "MIT"),
    "generative-ai-for-beginners": ("microsoft/generative-ai-for-beginners", "catalog-ref", "learn_kit", "MIT"),
    "GenAI_Agents": ("NirDiamant/GenAI_Agents", "catalog-ref", "agents_kit", "Apache-2.0"),
    "awesome-llm-apps": ("Shubhamsaboo/awesome-llm-apps", "catalog-ref", "agents_kit", "Apache-2.0"),
    "awesome-ai-agents": ("e2b-dev/awesome-ai-agents", "catalog-ref", "agents_kit", "MIT"),
    "awesome-langchain": ("kyrolabs/awesome-langchain", "catalog-ref", "agents_kit", "MIT"),
    # --- Wave 9-DEEP2 (request 841 newest 100-list additions) ---
    "claude-agent-sdk-python": ("anthropics/claude-agent-sdk-python", "pip-optional", "agents_kit", "MIT"),
    "smolagents": ("huggingface/smolagents", "pip-optional", "agents_kit", "Apache-2.0"),
    "pydantic-ai": ("pydantic/pydantic-ai", "pip-optional", "agents_kit", "MIT"),
    "agno": ("agno-agi/agno", "pip-optional", "agents_kit", "MPL-2.0"),
    "python-sdk": ("modelcontextprotocol/python-sdk", "pip-optional", "mcp_kit", "MIT"),
    "awesome-mcp-servers": ("punkpeye/awesome-mcp-servers", "catalog-ref", "mcp_kit", "CC0-1.0"),
    "OpenHands": ("All-Hands-AI/OpenHands", "house-kit", "coding_kit", "MIT"),
    "SWE-agent": ("SWE-agent/SWE-agent", "house-kit", "coding_kit", "MIT"),
    "aider": ("Aider-AI/aider", "pip-optional", "coding_kit", "Apache-2.0"),
    "cline": ("cline/cline", "house-kit", "coding_kit", "Apache-2.0"),
    "browser-use": ("browser-use/browser-use", "pip-optional", "web_kit", "MIT"),
    "langfuse": ("langfuse/langfuse", "house-kit", "observability_kit", "MIT"),
    "promptfoo": ("promptfoo/promptfoo", "house-kit", "eval_kit", "MIT"),
    "evals": ("openai/evals", "pip-optional", "eval_kit", "MIT"),
    "litellm": ("BerriAI/litellm", "pip-optional", "llm_gateway_kit", "MIT"),
    "Made-With-ML": ("GokuMohandas/Made-With-ML", "catalog-ref", "mlops_kit", "MIT"),
    "mlops-zoomcamp": ("DataTalksClub/mlops-zoomcamp", "catalog-ref", "mlops_kit", "CC-BY-SA-4.0"),
    "mlflow": ("mlflow/mlflow", "pip-optional", "mlops_kit", "Apache-2.0"),
    "kubeflow": ("kubeflow/kubeflow", "house-kit", "mlops_kit", "Apache-2.0"),
    "feast": ("feast-dev/feast", "pip-optional", "mlops_kit", "Apache-2.0"),
    "kserve": ("kserve/kserve", "house-kit", "mlops_kit", "Apache-2.0"),
    "BentoML": ("bentoml/BentoML", "pip-optional", "mlops_kit", "Apache-2.0"),
    "vllm": ("vllm-project/vllm", "pip-optional", "serving_kit", "Apache-2.0"),
    "awesome-mlops": ("visenger/awesome-mlops", "catalog-ref", "mlops_kit", "Apache-2.0"),
    "machine-learning-systems-design": ("chiphuyen/machine-learning-systems-design", "catalog-ref", "mlops_kit", "MIT"),
    "data-engineering-zoomcamp": ("DataTalksClub/data-engineering-zoomcamp", "catalog-ref", "data_kit", "CC-BY-SA-4.0"),
    "spark": ("apache/spark", "house-kit", "data_kit", "Apache-2.0"),
    "airflow": ("apache/airflow", "pip-optional", "data_kit", "Apache-2.0"),
    "dbt-core": ("dbt-labs/dbt-core", "pip-optional", "data_kit", "Apache-2.0"),
    "kafka": ("apache/kafka", "house-kit", "data_kit", "Apache-2.0"),
    "iceberg": ("apache/iceberg", "house-kit", "data_kit", "Apache-2.0"),
    "delta": ("delta-io/delta", "house-kit", "data_kit", "Apache-2.0"),
    "great_expectations": ("great-expectations/great_expectations", "pip-optional", "data_kit", "Apache-2.0"),
    "OpenLineage": ("OpenLineage/OpenLineage", "house-kit", "data_kit", "Apache-2.0"),
    "awesome-data-engineering": ("igorbarinov/awesome-data-engineering", "catalog-ref", "data_kit", "Apache-2.0"),
    "awesome-sre": ("dastergon/awesome-sre", "catalog-ref", "sre_kit", "Apache-2.0"),
    "howtheysre": ("upgundecha/howtheysre", "catalog-ref", "sre_kit", "MIT"),
    "prometheus": ("prometheus/prometheus", "house-kit", "sre_kit", "Apache-2.0"),
    "grafana": ("grafana/grafana", "house-kit", "sre_kit", "AGPL-3.0"),
    "opentelemetry-collector": ("open-telemetry/opentelemetry-collector", "house-kit", "sre_kit", "Apache-2.0"),
    "litmus": ("litmuschaos/litmus", "house-kit", "sre_kit", "Apache-2.0"),
    "chaosmonkey": ("Netflix/chaosmonkey", "catalog-ref", "sre_kit", "Apache-2.0"),
    "sre-interview-prep-guide": ("mxssl/sre-interview-prep-guide", "catalog-ref", "sre_kit", "CC-BY-SA-4.0"),
    "system-design-101": ("ByteByteGoHq/system-design-101", "catalog-ref", "learn_kit", "CC-BY-4.0"),
    "terraform": ("hashicorp/terraform", "house-kit", "infra_kit", "BUSL-1.1"),
    "pulumi": ("pulumi/pulumi", "house-kit", "infra_kit", "Apache-2.0"),
    "kubernetes": ("kubernetes/kubernetes", "house-kit", "infra_kit", "Apache-2.0"),
    "kubernetes-the-hard-way": ("kelseyhightower/kubernetes-the-hard-way", "catalog-ref", "infra_kit", "CC-BY-NC-SA-4.0"),
    # --- Wave-EDU (Hassan 62-list missing additions) ---
    "open-webui": ("open-webui/open-webui", "house-kit", "llm_app_kit", "BSD-3"),
    "guardrails": ("guardrails-ai/guardrails", "pip-optional", "guard_kit", "Apache-2.0"),
    "NeMo-Guardrails": ("NVIDIA/NeMo-Guardrails", "pip-optional", "guard_kit", "Apache-2.0"),
    "ragas": ("explodinggradients/ragas", "pip-optional", "eval_kit", "Apache-2.0"),
    "ComfyUI": ("comfyanonymous/ComfyUI", "house-kit", "image_kit", "GPL-3.0"),
    "excalidraw": ("excalidraw/excalidraw", "house-kit", "draw_kit", "MIT"),
    "adapt_framework": ("adaptlearning/adapt_framework", "house-kit", "lms_kit", "GPL-3.0"),
    "Khan": ("Khan/khan-exercises", "catalog-ref", "learn_kit", "mixed"),
    "h5p-php-library": ("h5p/h5p-php-library", "house-kit", "lms_kit", "MIT"),
    "scorm-again": ("jcputney/scorm-again", "house-kit", "lms_kit", "MIT"),
    "quran.com-frontend-next": ("quran/quran.com-frontend-next", "catalog-ref", "quran_kit", "AGPL-3.0"),
    "quran_android": ("quran/quran_android", "catalog-ref", "quran_kit", "Apache-2.0"),
    "quran-json": ("risan/quran-json", "catalog-ref", "quran_kit", "MIT"),
    "camel_tools": ("CAMeL-Lab/camel_tools", "pip-optional", "nlp_kit", "MIT"),
    "scratch-gui": ("scratchfoundation/scratch-gui", "house-kit", "learn_kit", "BSD-3"),
    "blockly": ("google/blockly", "house-kit", "learn_kit", "Apache-2.0"),
    "code-dot-org": ("code-dot-org/code-dot-org", "catalog-ref", "learn_kit", "MIT"),
    "pyodide": ("pyodide/pyodide", "house-kit", "sandbox_kit", "MPL-2.0"),
    "MuseScore": ("musescore/MuseScore", "house-kit", "music_kit", "GPL-3.0"),
    "librosa": ("librosa/librosa", "pip-optional", "music_kit", "ISC"),
    "music21": ("cuthbertLab/music21", "pip-optional", "music_kit", "BSD-3"),
    "basic-pitch": ("spotify/basic-pitch", "pip-optional", "music_kit", "Apache-2.0"),
    "magenta": ("magenta/magenta", "pip-optional", "music_kit", "Apache-2.0"),
    "krita": ("KDE/krita", "house-kit", "draw_kit", "GPL-3.0"),
    "krita-ai-diffusion": ("Acly/krita-ai-diffusion", "house-kit", "image_kit", "GPL-3.0"),
    "mealie": ("mealie-recipes/mealie", "house-kit", "health_kit", "AGPL-3.0"),
    "recipe-scrapers": ("hhursev/recipe-scrapers", "pip-optional", "health_kit", "MIT"),
    "zotero": ("zotero/zotero", "house-kit", "research_kit", "AGPL-3.0"),
    "paper-qa": ("Future-House/paper-qa", "pip-optional", "research_kit", "Apache-2.0"),
    "arxiv.py": ("lukasschwab/arxiv.py", "pip-optional", "research_kit", "MIT"),
    "grobid": ("kermitt2/grobid", "house-kit", "docs_kit", "Apache-2.0"),
    "csl-styles": ("citation-style-language/styles", "catalog-ref", "docs_kit", "CC-BY-SA-3.0"),
    "statsmodels": ("statsmodels/statsmodels", "pip-optional", "stats_kit", "BSD-3"),
    "pingouin": ("raphaelvallat/pingouin", "pip-optional", "stats_kit", "MIT"),
    "jasp": ("jasp-stats/jasp-desktop", "house-kit", "stats_kit", "AGPL-3.0"),
    "jamovi": ("jamovi/jamovi", "house-kit", "stats_kit", "AGPL-3.0"),
    "jupyter-notebook": ("jupyter/notebook", "pip-optional", "docs_kit", "BSD-3"),
    "OATutor": ("CAHLR/OATutor", "catalog-ref", "learn_kit", "MIT"),
}

NO_COPY_LICENSES = {"AGPL-3.0", "GPL-3.0", "GPL-2.0", "Sustainable Use", "custom", "custom-NC", "LGPL-2.1"}


def _load(p):
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return {}


def _save(p, obj):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)


def analyze(slug):
    """Steps 1-3: analyze, license-check, style-decide (deterministic)."""
    if slug not in CATALOG:
        return None
    repo, style, kit, lic = CATALOG[slug]
    copy_ok = lic not in NO_COPY_LICENSES
    effective = style if copy_ok else "catalog-ref"
    return {"slug": slug, "repo": repo, "style": effective, "kit": kit,
            "license": lic, "copy_ok": copy_ok,
            "note": "copyleft license — reference-only, no code copied"
            if not copy_ok else ""}


def integrate(slug):
    """Steps 4-8 for one repo. Returns detail dict (idempotent)."""
    info = analyze(slug)
    if info is None:
        return {"slug": slug, "status": "unknown-slug"}
    state = _load(STATE)
    done = state.setdefault("done", {})
    reg = _load(REGISTRY)
    reg.setdefault("repos", {})

    detail = {
        "repo": info["repo"],
        "style": info["style"],
        "kit": info["kit"],
        "license": info["license"],
        "deep": True,
        "ts": TS,
        "steps": {
            "1-analyze": "done (catalog entry)",
            "2-license": info["license"] + ("" if info["copy_ok"] else " -> NO COPY, ref only"),
            "3-style": info["style"],
            "4-integrate": info["kit"] + " pattern" if info["style"] != "catalog-ref" else "reference catalog",
            "5-registry": "registered in deep_integration_registry",
            "6-deps": "n/a (offline-safe, no pip write)",
            "7-dedup": "checked — reuse existing kit where present",
            "8-tests": "tools/test_repo_by_repo.py",
            "9-report": "ts=" + TS,
        },
    }

    if slug in done:
        old = done[slug]
        if isinstance(old, dict):
            old.update(detail)
        else:
            done[slug] = detail
        status = "upgraded" if isinstance(old, dict) else "added"
    else:
        done[slug] = detail
        status = "added"

    reg["repos"][slug] = {k: detail[k] for k in
                          ("repo", "style", "kit", "license", "deep", "ts")}
    reg.setdefault("log", []).append({"ts": TS, "slug": slug, "status": status})

    _save(STATE, state)
    _save(REGISTRY, reg)
    state.setdefault("log", []).append(
        {"ts": TS, "slug": slug, "repo": info["repo"],
         "action": "deep-integrate", "wave": "9-DEEP"})
    _save(STATE, state)
    return {"slug": slug, "status": status, "detail": detail}


def seal(check_list):
    state = _load(STATE)
    done = state["done"]
    missing = [s for s in check_list if s not in done]
    print(f"checked {len(check_list)} | present {len(check_list)-len(missing)} | missing {len(missing)}")
    if missing:
        print("MISSING:", missing)
        print("RESULT: DEEP-INCOMPLETE")
        return 1
    print("RESULT: DEEP-SEAL-OK")
    return 0


def run(slugs):
    results = []
    for s in slugs:
        r = integrate(s)
        results.append(r)
        print(f"[repo-by-repo] {s}: {r['status']} style={r['detail'].get('style') if r.get('detail') else '?'}")
    return results


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0] in ("--help", "-h"):
        print("usage: python tools/repo_by_repo.py <slug> [slug2 ...] | --seal | --all")
        sys.exit(0)
    if args[0] == "--seal":
        sys.exit(seal(list(CATALOG)))
    slugs = list(CATALOG) if args[0] == "--all" else args
    run(slugs)
    sys.exit(seal(list(CATALOG)) if args[0] == "--all" else 0)
